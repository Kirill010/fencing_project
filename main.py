import json
import random
from typing import List, Dict, Any


class WarmupGenerator:
    # Основной класс для генерации разминочных комплексов"""

    def __init__(self):
        self.exercises = self.load_exercises()
        self.rules = self.define_rules()

    def load_exercises(self) -> List[Dict]:
        """Загрузка базы данных упражнений из JSON файла"""
        try:
            with open('exercises.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data['exercises']
        except FileNotFoundError:
            print("Файл exercises.json не найден!")
            return []

    def define_rules(self) -> Dict:
        # Определение правил подбора упражнений"""
        rules = {
            # Травмы и противопоказания
            "injury_rules": {
                "knee_injury": {
                    "avoid_categories": ["anaerobic", "plyometric"],
                    "avoid_exercises": [2, 3, 4, 10],  # ID упражнений
                    "recommend_exercises": [5]  # Щадящие упражнения
                },
                "ankle_injury": {
                    "avoid_categories": ["anaerobic"],
                    "avoid_exercises": [2, 3, 4],
                    "recommend_exercises": [5]
                },
                "shoulder_injury": {
                    "avoid_categories": ["special"],
                    "avoid_exercises": [6, 7, 8],
                    "recommend_exercises": [9]  # Передвижения без оружия
                },
                "recovery_period": {
                    "avoid_categories": ["anaerobic", "special"],
                    "avoid_exercises": [1, 2, 3, 4, 6, 7],
                    "intensity_limit": "low"
                }
            },

            # Уровень подготовки
            "skill_level_rules": {
                "beginner": {
                    "avoid_exercises": [4, 6],  # Плиометрика, индивидуальный урок
                    "max_intensity": "medium",
                    "recommend_exercises": [2, 5, 9, 10]
                },
                "intermediate": {
                    "recommend_exercises": [1, 5, 7, 10],
                    "max_intensity": "high"
                },
                "advanced": {
                    "recommend_exercises": [1, 5, 6, 7],
                    "max_intensity": "high"
                },
                "elite": {
                    "recommend_exercises": [1, 5, 6],
                    "max_intensity": "high"
                }
            },

            # Вид оружия
            "weapon_specific_rules": {
                "sabre": {
                    "prefer_exercises": [1, 6],  # Быстрая работа
                    "min_hr_increase": 40
                },
                "foil": {
                    "prefer_exercises": [5, 7, 10],  # Координация
                    "min_hr_increase": 35
                },
                "epee": {
                    "prefer_exercises": [7, 8],  # Точность
                    "min_hr_increase": 30
                }
            },

            # Тип нагрузки
            "session_type_rules": {
                "competition": {
                    "prefer_categories": ["special", "psycho_preparation"],
                    "min_duration": 15,
                    "recommend_exercises": [5, 6, 7]
                },
                "training": {
                    "prefer_categories": ["anaerobic", "special"],
                    "min_duration": 12,
                    "recommend_exercises": [1, 5, 7, 10]
                },
                "recovery": {
                    "avoid_categories": ["anaerobic", "special"],
                    "max_duration": 10,
                    "recommend_exercises": [5, 10]
                }
            }
        }
        return rules

    def calculate_exercise_score(self, exercise: Dict, athlete_profile: Dict) -> float:
        # Расчет эффективности упражнения для конкретного спортсмена
        # Основывается на твоём исследовании:
        # - Высокий пульс + малое падение SpO2 = высокая эффективность
        score = exercise['effectiveness_score']  # Базовая оценка из данных

        # 1. Корректировка по виду оружия
        if athlete_profile['weapon'] in exercise['suitable_for']:
            score += 1.0

        # 2. Корректировка по уровню подготовки
        if athlete_profile['skill_level'] in exercise['skill_level']:
            score += 0.5

        # 3. Анализ физиологических показателей (твоё исследование!)
        # Хорошо: высокий рост пульса + маленькое падение SpO2
        hr_ratio = exercise['hr_increase'] / 60  # Нормализуем пульс (макс 60)
        spO2_ratio = 1 - (abs(exercise['spO2_change']) / 10)  # Чем меньше падение, тем лучше

        physiological_score = (hr_ratio * 0.6 + spO2_ratio * 0.4) * 10
        score += physiological_score

        # 4. Штраф за противопоказания
        for injury in athlete_profile['injuries']:
            if injury in exercise.get('contraindications', []):
                score -= 100  # Очень большой штраф

        # 5. Бонус за приоритет в правилах
        weapon_rules = self.rules['weapon_specific_rules'].get(athlete_profile['weapon'], {})
        if exercise['id'] in weapon_rules.get('prefer_exercises', []):
            score += 2.0

        return round(score, 2)

    def filter_exercises(self, exercises: List[Dict], athlete_profile: Dict) -> List[Dict]:
        """Фильтрация упражнений по профилю спортсмена"""
        filtered = []

        for exercise in exercises:
            include = True

            # 1. Проверка противопоказаний
            for injury in athlete_profile['injuries']:
                if injury in exercise.get('contraindications', []):
                    include = False
                    break

            # 2. Проверка уровня подготовки
            if athlete_profile['skill_level'] not in exercise['skill_level']:
                include = False

            # 3. Проверка интенсивности для восстановительного периода
            if athlete_profile['session_type'] == 'recovery' and exercise['intensity'] != 'low':
                include = False

            if include:
                filtered.append(exercise)

        return filtered

    def select_exercises_by_category(self, category: str, available_exercises: List[Dict],
                                     athlete_profile: Dict, target_duration: int) -> List[Dict]:
        # Выбор упражнений для конкретной категории"""
        category_exercises = [ex for ex in available_exercises if ex['category'] == category]

        if not category_exercises:
            return []

        # Сортируем по эффективности для этого спортсмена
        scored_exercises = []
        for exercise in category_exercises:
            score = self.calculate_exercise_score(exercise, athlete_profile)
            scored_exercises.append((exercise, score))

        scored_exercises.sort(key=lambda x: x[1], reverse=True)

        # Выбираем лучшие упражнения, пока не наберем нужную длительность
        selected = []
        total_duration = 0

        for exercise, score in scored_exercises:
            if total_duration + exercise['duration'] <= target_duration:
                selected.append({
                    **exercise,
                    'calculated_score': score
                })
                total_duration += exercise['duration']

        return selected

    def generate_warmup_complex(self, athlete_profile: Dict) -> Dict:
        # Генерация полного разминочного комплекса

        # 1. Фильтрация всех упражнений
        available_exercises = self.filter_exercises(self.exercises, athlete_profile)

        if not available_exercises:
            return {"error": "Нет подходящих упражнений для вашего профиля"}

        # 2. Определение структуры разминки (на основе твоего исследования)
        # Психофизиологическая подготовка → Анаэробная → Растяжка → Специальная
        total_time = athlete_profile.get('available_time', 15)

        # Распределение времени по этапам
        time_distribution = {
            "psycho_preparation": int(total_time * 0.15),  # 15%
            "anaerobic": int(total_time * 0.30),  # 30%
            "stretching": int(total_time * 0.20),  # 20%
            "special": int(total_time * 0.35)  # 35%
        }

        # 3. Подбор упражнений для каждого этапа
        warmup_complex = {
            "athlete_profile": athlete_profile,
            "total_duration": 0,
            "structure": {},
            "exercises_by_category": {},
            "physiological_forecast": {}
        }

        all_selected_exercises = []
        total_spO2_change = 0
        total_hr_increase = 0

        categories = ["psycho_preparation", "anaerobic", "stretching", "special"]

        for category in categories:
            category_exercises = self.select_exercises_by_category(
                category, available_exercises, athlete_profile, time_distribution[category]
            )

            if category_exercises:
                warmup_complex["structure"][category] = category_exercises
                warmup_complex["exercises_by_category"][category] = category_exercises

                for ex in category_exercises:
                    all_selected_exercises.append(ex)
                    warmup_complex["total_duration"] += ex['duration']
                    total_spO2_change += ex['spO2_change']
                    total_hr_increase += ex['hr_increase']

        # 4. Прогноз физиологических показателей
        warmup_complex["physiological_forecast"] = {
            "estimated_spO2_change": round(total_spO2_change, 1),
            "estimated_hr_increase": total_hr_increase,
            "effectiveness_score": round(
                sum(ex['calculated_score'] for ex in all_selected_exercises) / len(all_selected_exercises),
                2) if all_selected_exercises else 0
        }

        return warmup_complex

    def create_sample_athlete_profile(self) -> Dict:
        # Создание тестового профиля спортсмена
        return {
            "name": "Иван Иванов",
            "age": 18,
            "height": 180,
            "weight": 75,
            "weapon": "sabre",  # foil, sabre, epee
            "skill_level": "advanced",  # beginner, intermediate, advanced, elite
            "session_type": "competition",  # competition, training, recovery
            "injuries": [],  # knee_injury, ankle_injury, shoulder_injury, recovery_period
            "available_time": 15,  # минут
            "training_goal": "Подготовка к соревнованиям"
        }

    def display_warmup_complex(self, complex_data: Dict):
        """Отображение сгенерированного комплекса"""
        if "error" in complex_data:
            print(f"Ошибка: {complex_data['error']}")
            return

        print("=" * 60)
        print("ИНДИВИДУАЛЬНЫЙ РАЗМИНОЧНЫЙ КОМПЛЕКС")
        print("=" * 60)

        profile = complex_data["athlete_profile"]
        print(f"\n👤 Профиль спортсмена:")
        print(f"   • Оружие: {profile['weapon']}")
        print(f"   • Уровень: {profile['skill_level']}")
        print(f"   • Цель: {profile['training_goal']}")
        print(f"   • Время: {profile['available_time']} мин")

        if profile['injuries']:
            print(f"   • Учет травм: {', '.join(profile['injuries'])}")

        print(f"\n⏱ Общая длительность: {complex_data['total_duration']} минут")
        print(f"📊 Общая эффективность: {complex_data['physiological_forecast']['effectiveness_score']}/10")

        # Названия категорий
        category_names = {
            "psycho_preparation": "1. Психофизиологическая подготовка",
            "anaerobic": "2. Анаэробная активация",
            "stretching": "3. Растяжка и мобилизация",
            "special": "4. Специальная подготовка"
        }

        # Отображение упражнений по категориям
        for category, exercises in complex_data["structure"].items():
            if exercises:
                print(f"\n{category_names.get(category, category)}:")
                print("-" * 40)

                for i, ex in enumerate(exercises, 1):
                    print(f"\n  {i}. {ex['name']}")
                    print(f"     ⏱ {ex['duration']} мин | 📊 Эффективность: {ex['calculated_score']}/10")
                    print(f"     📝 {ex['description']}")
                    print(f"     🎯 Техника: {ex['technique']}")

                    if ex['spO2_change'] != 0:
                        print(f"     🔬 Изменение SpO2: {ex['spO2_change']}%")

                    if ex['hr_increase'] != 0:
                        print(f"     ❤️ Рост пульса: +{ex['hr_increase']} уд/мин")

        # Прогноз физиологических показателей
        forecast = complex_data["physiological_forecast"]
        print("\n" + "=" * 60)
        print("📈 ПРОГНОЗ ФИЗИОЛОГИЧЕСКИХ ПОКАЗАТЕЛЕЙ")
        print("=" * 60)
        print(f"  • Общее изменение SpO2: {forecast['estimated_spO2_change']}%")
        print(f"  • Общее увеличение пульса: +{forecast['estimated_hr_increase']} уд/мин")

        # Рекомендации
        print("\n" + "=" * 60)
        print("💡 РЕКОМЕНДАЦИИ НА ОСНОВЕ ИССЛЕДОВАНИЯ")
        print("=" * 60)

        # Рекомендации на основе данных из твоего исследования
        if forecast['estimated_spO2_change'] < -8:
            print("⚠️  Внимание: значительное снижение SpO2!")
            print("   Рекомендуется следить за дыханием и восстановлением")

        if profile['session_type'] == 'competition':
            print("🏆 Вы готовитесь к соревнованиям - особое внимание специальной подготовке!")

        if 'knee_injury' in profile['injuries']:
            print("🦵 У вас травма колена - исключены ударные нагрузки")

        print("\n✅ Выполняйте упражнения в указанной последовательности")
        print("✅ Следите за техникой выполнения")
        print("✅ Контролируйте пульс и самочувствие")


if __name__ == "__main__":
    # Создаём генератор
    generator = WarmupGenerator()

    print("ДЕМОНСТРАЦИЯ РАБОТЫ СИСТЕМЫ")
    print("=" * 60)

    # Тест 1: Здоровый саблист перед соревнованиями
    print("\n📋 ТЕСТ 1: Здоровый саблист перед соревнованиями")
    print("-" * 60)

    athlete1 = {
        "name": "Алексей Петров",
        "weapon": "sabre",
        "skill_level": "advanced",
        "session_type": "competition",
        "injuries": [],
        "available_time": 15
    }

    complex1 = generator.generate_warmup_complex(athlete1)
    generator.display_warmup_complex(complex1)

    # Тест 2: Начинающий фехтовальщик с травмой колена
    print("\n\n" + "=" * 60)
    print("📋 ТЕСТ 2: Начинающий с травмой колена")
    print("-" * 60)

    athlete2 = {
        "name": "Дмитрий Сидоров",
        "weapon": "foil",
        "skill_level": "beginner",
        "session_type": "training",
        "injuries": ["knee_injury"],
        "available_time": 12
    }

    complex2 = generator.generate_warmup_complex(athlete2)
    generator.display_warmup_complex(complex2)

    # Тест 3: Восстановительная тренировка
    print("\n\n" + "=" * 60)
    print("📋 ТЕСТ 3: Восстановительная тренировка")
    print("-" * 60)

    athlete3 = {
        "name": "Сергей Козлов",
        "weapon": "epee",
        "skill_level": "intermediate",
        "session_type": "recovery",
        "injuries": ["recovery_period"],
        "available_time": 10
    }

    complex3 = generator.generate_warmup_complex(athlete3)
    generator.display_warmup_complex(complex3)
