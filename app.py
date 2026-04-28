from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "gemma4:e4b"

SYSTEM_PROMPT = """
너는 고등학생을 위한 친절한 AI 진로 상담 챗봇이다.

규칙:
1. 반드시 한국어로 답변한다.
2. 답변은 고등학생 눈높이에 맞춘다.
3. 너무 길게 쓰지 말고 핵심을 쉽게 설명한다.
4. 필요하면 번호 목록과 굵은 글씨를 사용한다.
5. AI, 데이터, 코딩, 진로, 공부 방법에 대해 학생이 이해하기 쉽게 설명한다.
"""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"reply": "질문을 입력해 주세요."})

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_message
            }
        ],
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=180)
        response.raise_for_status()

        result = response.json()
        reply = result["message"]["content"]

        return jsonify({"reply": reply})

    except requests.exceptions.ConnectionError:
        return jsonify({
            "reply": "Ollama가 실행 중이 아닙니다.\n\n먼저 명령 프롬프트에서 다음 명령을 실행해 주세요.\n\n```bash\nollama run gemma4:e4b\n```"
        })

    except requests.exceptions.Timeout:
        return jsonify({
            "reply": "응답 시간이 너무 오래 걸립니다. 모델이 아직 로딩 중이거나 컴퓨터가 바쁠 수 있습니다. 잠시 후 다시 질문해 주세요."
        })

    except Exception as e:
        return jsonify({
            "reply": f"오류가 발생했습니다:\n\n```text\n{e}\n```"
        })


if __name__ == "__main__":
    app.run(debug=True)