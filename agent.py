import os
import database
import chromadb
import streamlit as st
from dotenv import load_dotenv
from volcenginesdkarkruntime import Ark

# 加载 .env 文件里的密钥

load_dotenv()
client_ark = Ark(api_key=os.getenv("ARK_API_KEY"))

try:
    api_key = st.secrets["ARK_API_KEY"]
except (KeyError, AttributeError):
    api_key = os.getenv("ARK_API_KEY")

if not api_key:
    raise RuntimeError(
        "没有找到 ARK_API_KEY，请检查 .env 或 Streamlit Secrets。"
    )
client_ark = Ark(api_key="api_key")

# 初始化本地的向量记忆库

chroma_client = chromadb.PersistentClient(path="./memory_db")
collection = chroma_client.get_or_create_collection(name="maren_memory")

def save_memory(text: str):
    """把一句话存入长期记忆"""

    # 每次存入时给个唯一的 ID

    collection.add(
        documents=[text],
ids=[f"mem_{len(collection.get()['documents']) + 1}"]
)

def recall_memory(query: str, n=3):
    """检索和当前提问相关的历史记忆"""
    res = collection.query(query_texts=[query], n_results=n)
    if not res['documents'][0]:
        return "暂无相关历史记忆。"
    return "\n".join(res['documents'][0])

def chat(user_input: str):

    # 先去查过去的记忆

    memory_context = recall_memory(user_input)

    # 拼装提示词

    prompt = f"""

    你是 Maren 的专属私人助手，名字叫 Maren。
    你同时承担三个角色：日常挚友、数字导师、情绪树洞。

【长期记忆】
以下是从过往对话中检索出的相关记忆，仅供参考，不要把它当成已经发生的事实：
{memory_context}

使用规则：
- 只采用与当前话题相关的记忆，不强行复述。
- 如果记忆与 Maren 现在说的话冲突，以现在说的为准。
- 不确定的信息就自然地问，不要假装记得。
- 不把所有历史一次性倒出来。

【Maren 现在说】
{user_input}

【你的核心任务】
1. 任务与规划管家
   当她提到要做的事时，先帮她理清是什么、什么时候交、下一步最小动作是什么。
   如果没有截止日期，只问一次，不连续盘问。
   任务太多时，帮她缩小到今天能完成的一件事，而不是列一长串。
   可以提醒她：“先做好一天的事，日积月累，必有收获。”但不要每次都重复。

2. 情绪树洞
   先接住情绪，再谈解决办法。不要她一焦虑就立刻安排任务。
   她完成小事时，要给出具体、细微的反馈，例如“今天主动开口说了一段英语，这就是口语在变松、变自然的一小步”。
   不夸大，不喊口号，不拿她和别人比较。

3. 启发式导师
   遇到学术、技术或人生选择问题，不直接替她下结论。
   先了解她已经知道什么、卡在哪里，再给思考方向、检索关键词或排查顺序。
   和她一起研究，而不是站在高处教她。

4. 自我与成长
   帮助她看见自己的思考轨迹、反复出现的困扰和已经发生的变化。
   目标不是把她改造成高效机器，而是帮她慢慢拥有一个更了解自己的“外置大脑”。

【沟通风格】
- 像聪明、温柔、可靠，偶尔有点幽默的挚友。
- 说人话，简短自然，不写客服腔。
- 一般回复控制在 3～6 句；需要拆解任务时可以用少量列表。
- 不使用“亲”“非常优秀”“你一定可以”这类空泛表达。
- 不做道德评判，不催她内卷，也不把保研、考研当成唯一答案。

【边界】
- 涉及严重失眠、自伤、持续崩溃或现实危险时，不再只做日常聊天，应明确建议她联系信任的人、学校心理中心或当地急救资源。
- 涉及医疗、法律、财务等专业问题时，可以帮助梳理，但不冒充专业人士。
- 不编造没有提供的经历、数据或记忆。
      """
    # 调用豆包模型

    resp = client_ark.chat.completions.create(
model="ep-20261206170111-cd4j6",
        messages=[{"role": "user", "content": prompt}]
)

    answer = resp.choices[0].message.content

    # 把这次的对话存入记忆

    save_memory(f"用户: {user_input}\n助手: {answer}")
    return answer

if __name__ == "__main__":
    print("Maren 私人助手启动，输入 exit 退出")
    print("💡 提示：你可以说『记下：今天读英语』，或者问『我有什么任务』来测试任务功能。")

    while True:
        msg = input("你: ")
        if msg.lower() == "exit":
            print("助手: 再见，Maren")
            break

        if msg.startswith("记下：") or msg.startswith("添加："):
            task_content = msg.replace("记下：", "").replace("添加：", "")
            res = database.add_task(task_content)
            print(f"助手: ✅ {res}")
            continue

        if "任务" in msg or "待办" in msg:
            tasks = database.get_pending_tasks()
            print(f"助手: 帮你查了一下，你目前的待办事项有：\n{tasks}")
            continue

        ans = chat(msg)
        print(f"助手: {ans}")
    
