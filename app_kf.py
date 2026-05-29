import xml.etree.ElementTree as ET
import threading
import requests
import json
import os
import config

from llm_services import get_text_model, get_vision_model
from database import crud
from flask import Flask, request, render_template_string
from core.wxcrypt.WXBizMsgCrypt import WXBizMsgCrypt

# 💡 初始化解耦后的工厂模型
text_llm = get_text_model()
vision_llm = get_vision_model()

app = Flask(__name__)

wxcpt = WXBizMsgCrypt(config.KF_TOKEN, config.KF_ENCODING_AES_KEY, config.WECHAT_CORP_ID)

if config.PROCESS_IMAGES and not os.path.exists(config.IMAGE_SAVE_PATH):
    os.makedirs(config.IMAGE_SAVE_PATH)

PROCESSED_MSG_IDS = set()
lock = threading.Lock()


@app.route('/', methods=['GET'])
def index():
    """图形化系统自检探针"""
    status = {
        "DB_CONFIG": {"name": "MySQL 数据库配置", "ok": False, "msg": ""},
        "WECHAT_CORP": {"name": "企业微信基础配置 (CorpID/Secret)", "ok": False, "msg": ""},
        "WECHAT_KF": {"name": "微信客服 API 配置 (Token/AESKey)", "ok": False, "msg": ""},
        "LLM_API": {"name": "AI 大模型 API Key", "ok": False, "msg": ""}
    }

    try:
        from database.database import SessionLocal
        from sqlalchemy import text
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        status["DB_CONFIG"]["ok"] = True
        status["DB_CONFIG"]["msg"] = "连接成功"
    except Exception as e:
        status["DB_CONFIG"]["msg"] = f"连接异常: {str(e)}"

    if config.WECHAT_CORP_ID and "ww" in config.WECHAT_CORP_ID:
        status["WECHAT_CORP"]["ok"] = True
        status["WECHAT_CORP"]["msg"] = "已配置"
    else:
        status["WECHAT_CORP"]["msg"] = "未配置正确的 CorpID"

    if config.KF_SECRET and config.KF_TOKEN:
        status["WECHAT_KF"]["ok"] = True
        status["WECHAT_KF"]["msg"] = "已配置"
    else:
        status["WECHAT_KF"]["msg"] = "缺失客服 Secret 或 Token"

    if config.DEEPSEEK_API_KEY and "sk-" in config.DEEPSEEK_API_KEY:
        status["LLM_API"]["ok"] = True
        status["LLM_API"]["msg"] = "DeepSeek Token 已配置"
    else:
        status["LLM_API"]["msg"] = "缺失有效的模型 API Key"

    html_template = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <title>WeChat AI Summarizer - 系统自检</title>
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; background: #f4f5f7; padding: 40px; color: #333; }
            .container { max-width: 600px; margin: 0 auto; background: #fff; padding: 30px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
            h2 { border-bottom: 2px solid #eee; padding-bottom: 10px; }
            .item { display: flex; justify-content: space-between; padding: 15px 0; border-bottom: 1px solid #fafafa; }
            .status-ok { color: #52c41a; font-weight: bold; }
            .status-err { color: #f5222d; font-weight: bold; }
            .msg { font-size: 0.9em; color: #888; display: block; margin-top: 5px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>🚀 系统部署自检看板</h2>
            {% for key, val in status.items() %}
            <div class="item">
                <div>
                    <strong>{{ val.name }}</strong>
                    <span class="msg">{{ val.msg }}</span>
                </div>
                <div class="{% if val.ok %}status-ok{% else %}status-err{% endif %}">
                    {% if val.ok %}✅ 正常{% else %}❌ 异常{% endif %}
                </div>
            </div>
            {% endfor %}
            <p style="margin-top: 20px; font-size: 0.9em; color: #666;">
                * 确保以上所有项均为绿色“正常”，方可保证客服链路完美运行。
            </p>
        </div>
    </body>
    </html>
    """
    return render_template_string(html_template, status=status)




@app.route('/kf_wechat', methods=['GET', 'POST'])
def kf_wechat_callback():
    if request.method == 'GET':
        ret, sEchoStr = wxcpt.VerifyURL(request.args.get('msg_signature', ''), request.args.get('timestamp', ''),
                                        request.args.get('nonce', ''), request.args.get('echostr', ''))
        return sEchoStr if ret == 0 else f"Error: {ret}"
    elif request.method == 'POST':
        ret, decrypted_xml = wxcpt.DecryptMsg(request.data, request.args.get('msg_signature', ''),
                                              request.args.get('timestamp', ''), request.args.get('nonce', ''))
        if ret == 0:
            xml_tree = ET.fromstring(decrypted_xml)
            if xml_tree.find('MsgType').text == 'event' and (
            xml_tree.find('Event').text if xml_tree.find('Event') is not None else '') == 'kf_msg_or_event':
                threading.Thread(target=process_kf_message, args=(xml_tree.find('Token').text,)).start()
        return "success"


def get_kf_access_token():
    return requests.get(
        f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={config.WECHAT_CORP_ID}&corpsecret={config.KF_SECRET}").json().get(
        'access_token')


def download_image(access_token, media_id):
    res = requests.get(f"https://qyapi.weixin.qq.com/cgi-bin/media/get?access_token={access_token}&media_id={media_id}")
    if res.headers.get('Content-Type') == 'image/jpeg':
        file_path = os.path.join(config.IMAGE_SAVE_PATH, f"{media_id}.jpg")
        with open(file_path, 'wb') as f: f.write(res.content)
        return file_path
    return None


def process_kf_message(sync_token):
    access_token = get_kf_access_token()
    if not access_token: return

    res = requests.post(f"https://qyapi.weixin.qq.com/cgi-bin/kf/sync_msg?access_token={access_token}",
                        json={"token": sync_token}).json()
    if res.get('errcode') != 0 or not res.get('msg_list'): return

    for msg in res['msg_list']:
        parent_msgid = msg.get('msgid')

        with lock:
            if parent_msgid in PROCESSED_MSG_IDS: continue
            PROCESSED_MSG_IDS.add(parent_msgid)
            if len(PROCESSED_MSG_IDS) > 1000: PROCESSED_MSG_IDS.clear()

        open_kfid, user_id = msg.get('open_kfid'), msg.get('external_userid')

        if crud.check_msg_exists(parent_msgid):
            send_kf_reply(access_token, user_id, open_kfid, "⚠️ 这条合并消息已被处理过。")
            continue

        if msg.get('msgtype') != 'merged_msg': continue

        history_list_for_ai, db_records_to_insert = [], []
        # print("*"*20)
        # print("处理合并消息:", msg)
        # print("*"*20)

        for item in msg.get('merged_msg', {}).get('item', []):
            try:
                inner_msg = json.loads(item.get('msg_content', '{}'))
                inner_type = inner_msg.get('msgtype')
                sender = item.get('sender_name', '未知')
                send_time = item.get('send_time')

                if inner_type == 'text':
                    text = inner_msg.get('text', {}).get('content', '')
                    line = f"{sender}: {text}" if config.ANALYZE_WITH_SENDER else text
                    history_list_for_ai.append(line)
                    db_records_to_insert.append(
                        crud.ChatMessage(parent_msgid=parent_msgid, open_kfid=open_kfid, user_id=user_id,
                                         sender_name=sender, content=text, send_time=send_time))

                elif inner_type == 'image' and config.PROCESS_IMAGES:
                    media_id = inner_msg.get('image', {}).get('media_id')
                    if not media_id: continue

                    # 1. 查库看有没有缓存总结
                    image_summary = crud.get_image_summary(media_id)

                    if not image_summary:
                        # 2. 没缓存，下载临时文件
                        temp_path = download_image(access_token, media_id)
                        if temp_path:
                            # 3. 调视觉大模型看图
                            image_summary = vision_llm.analyze_image(temp_path)
                            # 4. 存入数据库缓存
                            crud.save_image_summary(media_id, image_summary)
                            # 💡 5. 阅后即焚，立刻删除文件！
                            os.remove(temp_path)
                            print(f"图片 {media_id} 解析完毕，本地临时文件已清理。")

                    content_desc = f"[图片描述: {image_summary}]"
                    line = f"{sender}: {content_desc}" if config.ANALYZE_WITH_SENDER else content_desc
                    history_list_for_ai.append(line)
                    db_records_to_insert.append(
                        crud.ChatMessage(parent_msgid=parent_msgid, open_kfid=open_kfid, user_id=user_id,
                                         sender_name=sender, content=content_desc, send_time=send_time))

            except json.JSONDecodeError:
                continue

        text_to_analyze = "\n".join(history_list_for_ai)
        if text_to_analyze and db_records_to_insert:
            crud.save_merged_messages_bulk(db_records_to_insert)

            # 💡 调文本大模型总结全局
            ai_summary = text_llm.analyze_text(text_to_analyze)
            crud.save_summary(parent_msgid, ai_summary, model_used=config.TEXT_MODEL_PROVIDER)
            send_kf_reply(access_token, user_id, open_kfid, f"🤖 总结如下：\n\n{ai_summary}")


def send_kf_reply(access_token, touser, open_kfid, content):
    requests.post(f"https://qyapi.weixin.qq.com/cgi-bin/kf/send_msg?access_token={access_token}",
                  json={"touser": touser, "open_kfid": open_kfid, "msgtype": "text", "text": {"content": content}})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5005)
