import sqlite3

import streamlit as st
from code_editor import code_editor





# ============================================================
#  0. 시작 및 모듈 불러오기
# ============================================================

import db
from ai import ai_edit
db.init_db()






# ============================================================
#  1. 기본 설정
# ============================================================

# 초기값 및 session_state 변수
DEFAULT_TEXT = "# 문서 제목\n\n글을 작성하세요."

if "editor_seed" not in st.session_state: # 에디터에 주입할 텍스트(AI 기능을 통해 생성된 텍스트를 여기로 넣음)
    st.session_state.editor_seed = DEFAULT_TEXT

if "document" not in st.session_state: # 에디터가 반환하는 텍스트
    st.session_state.document = DEFAULT_TEXT

if "selected_text" not in st.session_state:
    st.session_state.selected_text = ""

if "last_event_id" not in st.session_state: # code editor가 동일한 이벤트를 주었을 때 무시하기 위해서 이벤트의 id를 저장함.
    st.session_state.last_event_id = ""

if "editor_version" not in st.session_state: # DB에서 문서를 새로 열었을 때마다 서로 다른 에디터로 취급받아야 하기 때문에 에디터 버전을 만들었음.
    st.session_state.editor_version = 0



# DB에 저장한 문서 열기
def open_document(doc_id):
    try:
        rows = db.load_docs(doc_id)
    except sqlite3.Error as e:
        st.session_state.load_error = f"문서를 불러오지 못했습니다: {e}"
        return

    if not rows:
        st.session_state.load_error = "문서를 찾을 수 없습니다."
        return

    _, name, text = rows[0]
    st.session_state.document = text if text is not None else "" # 저장된 텍스트를 불러옴
    st.session_state.editor_seed = st.session_state.document # editor에 초기에 넣을 값 지정
    st.session_state.doc_title = name
    st.session_state.selected_text = ""
    st.session_state.last_event_id = ""
    st.session_state.editor_version += 1 # editor 컴포넌트를 새 것으로 만들어서, 새로 editor_seed를 넣은 에디터를 불러오도록 함. 이거 없으면 계속 예전 에디터로 표시되면서, st.rerun()을 하기 전까지 계속 예전 editor_seed를 쓰는 바람에 에디터 텍스트가 저절로 바뀌는 버그가 발생함.
    st.session_state.pop("load_error", None)



# 제목 및 헤더 화면 렌더링 
st.set_page_config(page_title="Cowrite", layout="wide")
st.title("Cowrite")
st.markdown("**AI 내장** 글쓰기 도구, Cowrite")
st.divider()






# ============================================================
#  2. 화면 렌더링 및 code editor 이벤트 발생시 업데이트
# ============================================================

# ============================== 좌측(에디터) 렌더링 ==============================

left, right = st.columns(2)

with left:
    st.subheader("글 작성")

    response = code_editor(
        st.session_state.editor_seed,
        lang="markdown",
        height=[18, 24],
        options={"wrap": True}, # 화면 꽉 차면 줄바꿈으로 표시하라는 뜻임! 이거 안 하면 그냥 옆으로 빠져나가서 보기 불편하다.
        
        response_mode=["select", "debounce", "blur"], # 선택 텍스트 변경, 입력한 내용 변경, 편집기 포커스 해제시 response 보내기
        props={"debounceChangePeriod": 0}, # debounce(입력한 내용 변경)를 기다리는 시간을 0으로
        
        allow_reset=True,
        key=f"editor_{st.session_state.editor_version}",
    )

# ============================== 이벤트 발생시 업데이트 ==============================

# 새로운 이벤트가 발생했는지 확인
event_id = response.get("id", "")

if event_id != "" and event_id != st.session_state.last_event_id: # 이벤트가 없거나 이미 처리된 이벤트이면 건너뛰기
    st.session_state.last_event_id = event_id

    # 문서 전체 갱신 
    # (code-editor 라이브러리 문제) selection 이벤트가 발생했을 때 text값은 초기값(DEFAULT_TEXT)이라서, response.get("type") != "selection"를 넣어줘야 비주얼 버그가 안 생김
    if response.get("type") != "selection" and isinstance(response.get("text"), str):
        st.session_state.document = response["text"]

    # 선택된 텍스트 갱신
    st.session_state.selected_text = response.get("selected") or ""

# ============================== 우측(AI 기반 편집) 렌더링 ==============================

with right:
    st.subheader("AI로 편집")
    if st.session_state.selected_text:
        # 선택한 텍스트 띄우기
        st.code(st.session_state.selected_text, language=None)

        instruction = st.text_input("선택한 문장을 어떻게 바꿀까요?", key="instruction")

        if st.button("AI로 다듬기"):
            selected = st.session_state.selected_text

            if not instruction:
                st.warning("수정 방법을 입력해 주세요.")
            elif selected not in st.session_state.document:
                st.warning("선택한 부분을 문서에서 찾지 못했어요. 다시 선택해 주세요.")
            else:
                with st.spinner("AI가 수정하는 중..."):
                    new_part = ai_edit(st.session_state.document, selected, instruction)

                new_doc = st.session_state.document.replace(selected, new_part, 1) # AI가 수정한 부분으로 교체하기
                st.session_state.document = new_doc     # 미리보기용
                st.session_state.editor_seed = new_doc  # 다음 번에 코드가 실행될 때, editor에 new_doc이 들어감
                st.session_state.selected_text = ""     # 선택한 부분은 이미 AI가 수정해서 바뀌었으므로 비우기
                st.rerun() # 에디터는 이미 위에서 예전 텍스트가 포함된 채로 렌더링됐으므로, 새 editor_seed로 다시 그리기
    else:
        st.caption("왼쪽에서 문장을 드래그해 선택하세요.")



# ============================== 하단(미리보기) 렌더링 ==============================

st.divider()
st.markdown(st.session_state.document)






# ============================================================
#  3. 사이드바
# ============================================================

st.sidebar.header("저장 및 불러오기")
title = st.sidebar.text_input("제목", key="doc_title")

if st.sidebar.button("저장"):
    if title.strip() == "":
        st.sidebar.warning("제목을 입력해 주세요.")
    else:
        try:
            db.save_new((title.strip(), st.session_state.document))
        except sqlite3.Error as e:
            st.sidebar.error(f"저장하지 못했습니다: {e}")
        else:
            st.sidebar.success("문서를 저장했습니다.")

st.sidebar.divider()
st.sidebar.subheader("저장된 글")

if "load_error" in st.session_state:
    st.sidebar.error(st.session_state.load_error)

try:
    docs = db.load_all_docs()
except sqlite3.Error as e:
    st.sidebar.error(f"목록을 불러오지 못했습니다: {e}")
else:
    if not docs:
        st.sidebar.caption("저장된 글이 없습니다.")
    for doc_id, name, _ in docs:
        st.sidebar.button(name, key=f"doc_{doc_id}", on_click=open_document, args=(doc_id,)) # for문으로 순회하면서 버튼 만들기. 버튼은 각각 문서 이름으로 표시되고, 클릭했을 때 doc_id를 open_document의 매개변수로 넣어서 실행함.