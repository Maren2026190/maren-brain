import streamlit as st
st.write("当前读取的密钥前4位是：",
st.secrets.get("ARK_API_KEY","")
         [:4])

from agent import chat
import database

st.set_page_config(
    page_title="Maren 的专属助手",
    page_icon="🧠",
)

st.title("🧠 Maren 的专属数字大脑")
st.caption("我的私人助手、导师与树洞")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("今天想聊点什么？或者有什么新任务？")

if prompt:
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    query_words = ("查任务", "任务列表", "有哪些任务", "待办")

    if any(word in prompt for word in query_words):
        tasks = database.get_pending_tasks()

        if not tasks:
            answer = "目前没有查到未完成的任务。"
        else:
            # 如果返回的是 (content, deadline)，就用这里的格式
            answer = "目前的待办：\n\n" + "\n".join(
                f"- {content}｜截止：{deadline or '未定'}"
                for content, deadline in tasks
            )

    elif prompt.startswith(("记下：", "记下:", "添加：", "添加:")):
        task_content = (
            prompt.replace("记下：", "")
            .replace("记下:", "")
            .replace("添加：", "")
            .replace("添加:", "")
            .strip()
        )
        answer = database.add_task(task_content)

    else:
        with st.spinner("Maren 正在思考..."):
            answer = chat(prompt)

    with st.chat_message("assistant"):
        st.markdown(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )
