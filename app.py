from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "replace_this_with_a_random_secret_key"

# 동/호수 유효 범위
VALID_DONG = [201, 202, 203, 204]
VALID_HO = list(range(100, 2705))

# 퀴즈 데이터 (입주민만 아는 내용)
QUIZ = [
    {"q": "아파트 관리사무소 위치는?", "a": "2", "type": "number", "hint": "__층"},
    {"q": "우리 아파트 단지 정원은 어디에 있나요?", "a": "4", "type": "number", "hint": "__층"},
    {"q": "주차장 입구는 몇개인가요?", "a": "1", "type": "number", "hint": "__개"},
    {"q": "아파트 단지 정원에 출입하는 비밀번호는 ?", "a": "", "type": "text"},
    
    # 객관식 복수정답 문제
    {"q": "단지 내 헬스장 위치는?", 
     "a": ["3"], 
     "type": "multiple",
     "options": ["B2", "B1", "1", "2", "3", "4"]
    },
    {"q": "아파트단지 주차장 층을 모두 골라주세요", 
     "a": ["B2", "B1", "1", "2", "3"], 
     "type": "multiple",
     "options": ["B2", "B1", "1", "2", "3", "4"]
    },
    {"q": "상가 엘레베이터로 출입가능한 층을 모두 골라주세요", 
     "a": ["1", "2"], 
     "type": "multiple",
     "options": ["B2", "B1", "1", "2", "3", "4"]
    },
    {"q": "아파트 상가에 있지 않은 가게를 골라주세요", 
     "a": ["편의점"], 
     "type": "multiple",
     "options": ["치킨집", "카페", "미용실", "편의점", "옷가게"]
    }
]


KAKAO_LINK = "https://open.kakao.com/o/xxxxxx"

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        dong = request.form.get("dong")
        ho = request.form.get("ho")
        try:
            dong = int(dong)
            ho = int(ho)
        except:
            return render_template("index.html", error="숫자를 입력해주세요.")
        
        if dong not in VALID_DONG or ho not in VALID_HO:
            return render_template("index.html", error="올바른 동·호수를 입력해주세요.")
        
        session["dong"] = dong
        session["ho"] = ho
        session["quiz_index"] = 0
        session["score"] = 0
        return redirect(url_for("quiz"))
    
    return render_template("index.html", error=None)

@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    index = session.get("quiz_index", 0)
    score = session.get("score", 0)
    
    if index >= len(QUIZ):
        if score == len(QUIZ):
            return redirect(url_for("success"))
        else:
            session["quiz_index"] = 0
            session["score"] = 0
            return render_template("quiz.html", question=None, error="퀴즈 정답이 모두 맞아야 합니다. 다시 시작해주세요.")
    
    q = QUIZ[index]
    
    if request.method == "POST":
        if q["type"] == "multiple":
            # 체크박스는 리스트로 받음
            answer = request.form.getlist("answer")
            correct = q["a"]
            if set(answer) == set(correct):
                session["score"] = score + 1
        else:
            answer = request.form.get("answer", "").strip()
            correct = q["a"]

            if correct == "" and answer == "":
                session["score"] += 1  

            elif str(answer).lower() == str(correct).lower():
                session["score"] = score + 1
                
        session["quiz_index"] = index + 1
        return redirect(url_for("quiz"))
    
    return render_template("quiz.html",
                           question=q["q"],
                           qtype=q["type"],
                           hint=q.get("hint"),
                           options=q.get("options"),
                           error=None)

@app.route("/success")
def success():
    return render_template("success.html", link=KAKAO_LINK)

if __name__ == "__main__":
    app.run(debug=True)