```
import streamlit as st
import database
from agent import chat

st.set_page_config(
    page_title="Maren的专属助手",
    page_icon="🧠",
    layout="wide",
)

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("📊 我的私人仪表盘")
    st.subheader("📝 待办任务")

    pending_tasks = database.get_pending_tasks()

    if not pending_tasks:
        st.write("暂时没有待办。")
    else:
        for task in pending_tasks:
            st.write(f"- {task}")

    with st.expander("➕ 快速记个任务"):
        new_task = st.text_input("任务内容")

        if st.button("保存任务"):
            if new_task.strip():
                database.add_task(new_task.strip())
                st.success("任务已添加！")
                st.rerun()

    st.divider()
    st.subheader("📖 我的树洞")

    diaries = database.get_diaries()
    diary_text = "\n\n".join(str(item) for item in diaries) if diaries else "还没有记录。"

    st.text_area(
        "最近的感悟",
        value=diary_text,
        height=150,
        disabled=True,
    )

st.title("🧠 Maren 的专属数字大脑")
st.caption("我的私人助手、导师与树洞")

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
            answer = "目前的待办：\n\n" + "\n".join(
                f"- {task}" for task in tasks
            )

    elif prompt.startswith(("记下：", "记下:", "添加：", "添加:")):
        task_content = (
            prompt.replace("记下：", "")
            .replace("记下:", "")
            .replace("添加：", "")
            .replace("添加:", "")
            .strip()
        )

        database.add_task(task_content)
        answer = f"好，已经记下了：{task_content}"

    else:
        with st.spinner("Maren 正在思考..."):
            answer = chat(prompt)

    with st.chat_message("assistant"):
        st.markdown(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )
```
