from flask import Flask, render_template, request, jsonify
import json

app = Flask(__name__)

# Загружаем упражнения
with open('exercises.json', 'r', encoding='utf-8') as f:
    exercises_data = json.load(f)


@app.route('/')
def index():
    """Главная страница с анкетой"""
    return render_template('index.html')


@app.route('/api/generate', methods=['POST'])
def generate_warmup():
    """API для генерации разминочного комплекса"""
    try:
        # Получаем данные из формы
        athlete_data = request.json

        # Здесь можно добавить логику из WarmupGenerator
        # Для упрощения вернём примерный ответ

        response = {
            "status": "success",
            "athlete_profile": athlete_data,
            "warmup_complex": {
                "total_duration": 15,
                "exercises": [
                    {
                        "name": "Велотренажёр",
                        "duration": 5,
                        "description": "Интервальный режим для анаэробной активации"
                    },
                    {
                        "name": "Миофасциальный релиз",
                        "duration": 3,
                        "description": "Активация нейромышечных связей"
                    },
                    {
                        "name": "Индивидуальный урок",
                        "duration": 7,
                        "description": "Специальная подготовка с тренером"
                    }
                ]
            }
        }

        return jsonify(response)

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


@app.route('/result')
def result():
    """Страница с результатом"""
    return render_template('result.html')


if __name__ == '__main__':
    app.run(debug=True, port=5000)
    