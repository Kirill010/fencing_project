import json
import sys

def test_setup():
    # Проверка всех компонентов системы
    print("Проверка системы генерации разминочных комплексов")
    
    # Проверка базы данных упражнений
    try:
        with open('exercises.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            exercises = data.get('exercises', [])
            print(f"База данных загружена: {len(exercises)} упражнений")
            
            # Проверка структуры первого упражнения
            if exercises:
                required_fields = ['id', 'name', 'category', 'duration', 'effectiveness_score', 
                                 'spO2_change', 'hr_increase', 'suitable_for', 'contraindications',
                                 'skill_level', 'intensity', 'priority', 'session_type_suitable']
                first_ex = exercises[0]
                missing = [field for field in required_fields if field not in first_ex]
                if missing:
                    print(f"Предупреждение: отсутствуют поля: {', '.join(missing)}")
                else:
                    print("Структура упражнений корректна")
    except FileNotFoundError:
        print("Ошибка: файл exercises.json не найден")
        return False
    except json.JSONDecodeError as e:
        print(f"Ошибка: неверный формат JSON: {e}")
        return False
    
    # Проверка модуля генератора
    try:
        from main import WarmupGenerator
        generator = WarmupGenerator('exercises.json')
        print("Модуль main загружен успешно")
    except ImportError as e:
        print(f"Ошибка: не удалось импортировать main: {e}")
        return False
    except Exception as e:
        print(f"Ошибка при инициализации генератора: {e}")
        return False
    
    # Проверка Flask
    try:
        import flask
        print(f"Flask установлен (версия {flask.__version__})")
    except ImportError:
        print("Ошибка: Flask не установлен. Выполните: pip install -r requirements.txt")
        return False
    
    # Тестовая генерация комплекса
    try:
        test_profile = {
            'weapon': 'foil',
            'skill_level': 'intermediate',
            'session_type': 'competition',
            'available_time': 15,
            'injuries': []
        }
        result = generator.generate_complex(test_profile)
        if result.get('status') in ['success', 'warning']:
            complex_data = result.get('warmup_complex', {})
            exercises_count = len(complex_data.get('exercises', []))
            print(f"Тестовая генерация успешна: создан комплекс из {exercises_count} упражнений")
        else:
            print(f"Тестовая генерация вернула статус: {result.get('status')}")
    except Exception as e:
        print(f"Ошибка при тестовой генерации: {e}")
        return False
    
    print("Все проверки пройдены! Система готова к использованию.")
    print("\nДля запуска выполните: python app.py")
    return True

if __name__ == '__main__':
    success = test_setup()
    sys.exit(0 if success else 1)
