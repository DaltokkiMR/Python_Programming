import os
from dotenv import load_dotenv
from groq import Groq

SYSTEM_PROMPT = """
<docs>로 전체 글이 주어지며, <selected>로 수정할 부분이 주어집니다.
사용자의 요청에 따라 <selected> 부분만 수정해서 반환하세요. 이때, <docs>의 <selected> 부분을 해당 텍스트로 교체했을 때 자연스럽도록 해야 합니다.
반드시 다른 말 없이, 수정된 <selected> 부분만 반환해야 합니다. 부연 설명을 덧붙이거나, <selected> 범위를 밖의 텍스트까지 수정해서 반환하지 마세요.
다음은 예시입니다.

[입력]
<docs># 자기소개
안녕하세요, 제 이름은 홍길동입니다.
저는 한국고등학교 3학년 학생이며, 평소에 책을 읽는 것을 좋아합니다.</docs>
<selected>저는 평소에 책을 읽는 것을 좋아합니다.</selected>
내가 최근에 읽은 책 <논어>를 덧붙여서 문장을 수정해 줘.

[출력]
평소에 책을 읽는 것을 좋아하는데, 최근에는 <논어>를 읽었습니다.
"""

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

def ai_edit(docs, selected, instruction):
    completion = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": f"<docs>{docs}</docs>\n<selected>{selected}</selected>\n{instruction}"
            }
        ],
        temperature=0.6,
        max_completion_tokens=2048,
        top_p=0.95,
        reasoning_effort="medium",
        stream=False,
        stop=None
    )

    return completion.choices[0].message.content