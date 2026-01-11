# Алгоритм генерации персонализированных разминочных комплексов для фехтовальщиков
# Основан на исследовании взаимосвязи между эффективностью разминки, 
# оксигенацией мышц и пульсом.

import json
from typing import List, Dict, Any, Tuple


class WarmupGenerator:
    # Класс для генерации индивидуальных разминочных комплексов
    # на основе профиля спортсмена и базы данных упражнений.
    
    def __init__(self, exercises_file: str = 'exercises.json'):
        # Инициализация генератора.
        
        # Args: exercises_file: путь к файлу с базой данных упражнений

        self.exercises = self._load_exercises(exercises_file)
    
    def _load_exercises(self, file_path: str) -> List[Dict[str, Any]]:
        # Загрузка базы данных упражнений из JSON файла.
        
        # Args: file_path: путь к файлу
            
        # Returns: список упражнений

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('exercises', [])
        except FileNotFoundError:
            raise FileNotFoundError(f"Файл {file_path} не найден!")
        except json.JSONDecodeError:
            raise ValueError(f"Ошибка при чтении JSON файла {file_path}")
    
    def filter_exercises(self, athlete_profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        # Многоуровневая фильтрация упражнений на основе профиля спортсмена.
        
        # Этап 1: Фильтрация по противопоказаниям (ЖЕСТКИЙ ФИЛЬТР)
        # Этап 2: Фильтрация по уровню подготовки (ЖЕСТКИЙ ФИЛЬТР)
        # Этап 3: Фильтрация по типу сессии (МЯГКИЙ ФИЛЬТР - снижает приоритет)
        
        # Args: athlete_profile: профиль спортсмена с данными из анкеты
            
        # Returns: отфильтрованный список упражнений

        filtered = []
        injuries = athlete_profile.get('injuries', [])
        skill_level = athlete_profile.get('skill_level', '')
        session_type = athlete_profile.get('session_type', '')
        
        for exercise in self.exercises:
            # ЭТАП 1: Фильтр по противопоказаниям (ЖЕСТКИЙ)
            contraindications = exercise.get('contraindications', [])
            if any(injury in contraindications for injury in injuries):
                continue  # Исключаем упражнение
            
            # ЭТАП 2: Фильтр по уровню подготовки (ЖЕСТКИЙ)
            exercise_skill_levels = exercise.get('skill_level', [])
            if skill_level not in exercise_skill_levels:
                continue  # Исключаем упражнение
            
            # ЭТАП 3: Фильтр по типу сессии (МЯГКИЙ)
            # Для recovery сессии исключаем высокоинтенсивные упражнения
            if session_type == 'recovery' and exercise.get('intensity') == 'high':
                continue  # Исключаем высокоинтенсивные упражнения в восстановительный период
            
            # Добавляем упражнение в список кандидатов
            filtered.append(exercise)
        
        return filtered
    
    def calculate_effectiveness(self, exercise: Dict[str, Any], 
                                athlete_profile: Dict[str, Any]) -> float:
        # Расчет итогового балла эффективности упражнения для конкретного спортсмена.
        
        # Формула:
        # итоговый_балл = базовая_эффективность + комбинированный_балл + бонусы - штрафы
        
        # Где:
        # - базовая_эффективность = effectiveness_score (из эксперимента)
        # - комбинированный_балл = расчет на основе spO2_change и hr_increase
        # - бонусы = за соответствие виду оружия, типу сессии, приоритету
        # - штрафы = за несоответствие параметрам
        
        # Args:
        #     exercise: упражнение из базы данных
        #     athlete_profile: профиль спортсмена
            
        # Returns: итоговый балл эффективности

        # Базовая эффективность из эксперимента
        base_score = exercise.get('effectiveness_score', 0.0)
        
        # Расчет комбинированного балла на основе показателей оксигенации и пульса
        spO2_change = abs(exercise.get('spO2_change', 0.0))
        hr_increase = exercise.get('hr_increase', 0)
        
        # Балл оксигенации: чем меньше падение SpO2, тем выше балл
        # Максимальный балл = 10 (если spO2_change = 0)
        spO2_score = max(0, 10 - (spO2_change * 2))
        
        # Балл пульса: чем больше рост пульса, тем выше балл (но с ограничением)
        # Нормализуем до 10 баллов (максимальный hr_increase ~60)
        hr_score = min(10, hr_increase / 6.0)
        
        # Комбинированный балл (60% оксигенация, 40% пульс)
        combined_score = (spO2_score * 0.6) + (hr_score * 0.4)
        
        # БОНУСЫ
        bonuses = 0.0
        
        # Бонус за соответствие виду оружия
        weapon = athlete_profile.get('weapon', '')
        suitable_weapons = exercise.get('suitable_for', [])
        if weapon in suitable_weapons:
            bonuses += 1.0
        
        # Бонус за соответствие типу сессии
        session_type = athlete_profile.get('session_type', '')
        session_suitable = exercise.get('session_type_suitable', [])
        if session_type in session_suitable:
            bonuses += 0.5
        
        # Бонус за высокий приоритет
        priority = exercise.get('priority', 4)
        if priority == 1:
            bonuses += 0.5
        elif priority == 2:
            bonuses += 0.3
        
        # Бонус за соответствие интенсивности типу сессии
        intensity = exercise.get('intensity', 'medium')
        if session_type == 'competition' and intensity == 'high':
            bonuses += 0.3
        elif session_type == 'recovery' and intensity == 'low':
            bonuses += 0.3
        
        # ШТРАФЫ
        penalties = 0.0
        
        # Штраф за несоответствие виду оружия (если не подходит)
        if weapon not in suitable_weapons:
            penalties += 1.0
        
        # Штраф за несоответствие типу сессии
        if session_type not in session_suitable:
            penalties += 0.5
        
        # Штраф за низкий приоритет
        if priority >= 3:
            penalties += 0.3
        
        # Итоговый балл
        final_score = base_score + combined_score + bonuses - penalties
        
        return round(final_score, 2)
    
    def rank_exercises(self, filtered_exercises: List[Dict[str, Any]], 
                      athlete_profile: Dict[str, Any]) -> List[Tuple[Dict[str, Any], float]]:
        # Ранжирование отфильтрованных упражнений по эффективности.
        
        # Args:
        #     filtered_exercises: список отфильтрованных упражнений
        #     athlete_profile: профиль спортсмена
            
        # Returns: список кортежей (упражнение, балл эффективности), отсортированный по убыванию балла

        ranked = []
        
        for exercise in filtered_exercises:
            effectiveness = self.calculate_effectiveness(exercise, athlete_profile)
            ranked.append((exercise, effectiveness))
        
        # Сортировка по убыванию балла эффективности
        ranked.sort(key=lambda x: x[1], reverse=True)
        
        return ranked
    
    def generate_complex(self, athlete_profile: Dict[str, Any]) -> Dict[str, Any]:
        # Генерация персонализированного разминочного комплекса.
        
        # Алгоритм:
        # 1. Фильтрация упражнений
        # 2. Ранжирование по эффективности
        # 3. Подбор упражнений в рамках доступного времени
        # 4. Балансировка по категориям
        
        # Args: athlete_profile: профиль спортсмена
            
        # Returns: словарь с информацией о комплексе

        # Шаг 1: Фильтрация
        filtered = self.filter_exercises(athlete_profile)
        
        # Обработка граничного случая: нет подходящих упражнений
        if not filtered:
            return self._generate_fallback_complex(athlete_profile)
        
        # Шаг 2: Ранжирование
        ranked = self.rank_exercises(filtered, athlete_profile)
        
        # Шаг 3: Подбор упражнений
        available_time = athlete_profile.get('available_time', 15)
        selected_exercises = []
        used_time = 0
        categories_included = set()
        
        for exercise, score in ranked:
            duration = exercise.get('duration', 0)
            
            # Проверяем, помещается ли упражнение во время
            if used_time + duration <= available_time:
                selected_exercises.append({
                    'exercise': exercise,
                    'effectiveness_score': score,
                    'reason': self._get_selection_reason(exercise, athlete_profile)
                })
                used_time += duration
                categories_included.add(exercise.get('category', ''))
            
            # Если осталось меньше 2 минут, прекращаем подбор
            if available_time - used_time < 2:
                break
        
        # Шаг 4: Балансировка по категориям
        selected_exercises = self._balance_categories(
            selected_exercises, ranked, available_time, used_time
        )
        
        # Формирование результата
        return self._format_result(selected_exercises, athlete_profile, used_time)
    
    def _balance_categories(self, selected: List[Dict], ranked: List[Tuple], 
                           available_time: int, used_time: int) -> List[Dict]:
        # Балансировка комплекса по категориям упражнений.
        
        # Правила:
        # - Минимум 1 упражнение из категории "anaerobic"
        # - Минимум 1 упражнение из категории "special"
        # - Рекомендуется 1 упражнение из "stretching" или "psycho_preparation"
        
        # Args:
        #     selected: уже выбранные упражнения
        #     ranked: отсортированный список всех упражнений
        #     available_time: доступное время
        #     used_time: использованное время
            
        # Returns: сбалансированный список упражнений

        selected_categories = {ex['exercise'].get('category') for ex in selected}
        
        # Проверяем наличие обязательных категорий
        required_categories = ['anaerobic', 'special']
        missing_categories = [cat for cat in required_categories if cat not in selected_categories]
        
        # Добавляем упражнения из недостающих категорий
        for category in missing_categories:
            for exercise, score in ranked:
                if exercise.get('category') == category:
                    duration = exercise.get('duration', 0)
                    
                    # Проверяем, не добавлено ли уже это упражнение
                    if any(ex['exercise']['id'] == exercise['id'] for ex in selected):
                        continue
                    
                    # Если помещается во время, добавляем
                    if used_time + duration <= available_time:
                        selected.append({
                            'exercise': exercise,
                            'effectiveness_score': score,
                            'reason': f'Добавлено для балансировки категории "{category}"'
                        })
                        used_time += duration
                        break
        
        # Сортируем по приоритету и категориям для правильной последовательности
        # Сначала: low intensity, затем medium/high, затем special
        intensity_order = {'low': 1, 'medium': 2, 'high': 3}
        category_order = {'psycho_preparation': 1, 'stretching': 2, 'anaerobic': 3, 'special': 4}
        
        selected.sort(key=lambda x: (
            category_order.get(x['exercise'].get('category', ''), 5),
            intensity_order.get(x['exercise'].get('intensity', 'medium'), 2)
        ))
        
        return selected
    
    def _get_selection_reason(self, exercise: Dict, athlete_profile: Dict) -> str:
        # Генерация объяснения, почему выбрано это упражнение.
        
        # Args:
        #     exercise: упражнение
        #     athlete_profile: профиль спортсмена
            
        # Returns: строка с объяснением

        reasons = []
        
        if exercise.get('effectiveness_score', 0) >= 9.0:
            reasons.append("высокая эффективность по данным эксперимента")
        
        if exercise.get('priority') == 1:
            reasons.append("высший приоритет")
        
        weapon = athlete_profile.get('weapon', '')
        if weapon in exercise.get('suitable_for', []):
            reasons.append(f"оптимально для {weapon}")
        
        session_type = athlete_profile.get('session_type', '')
        if session_type in exercise.get('session_type_suitable', []):
            reasons.append(f"подходит для {session_type}")
        
        if not reasons:
            reasons.append("включено в комплекс")
        
        return ", ".join(reasons)
    
    def _format_result(self, selected_exercises: List[Dict], 
                      athlete_profile: Dict, total_duration: int) -> Dict[str, Any]:
        # Форматирование результата для отправки клиенту.
        
        # Args:
        #     selected_exercises: выбранные упражнения
        #     athlete_profile: профиль спортсмена
        #     total_duration: общая длительность комплекса
            
        # Returns: отформатированный результат

        exercises_list = []
        categories = set()
        total_effectiveness = 0.0
        
        for item in selected_exercises:
            exercise = item['exercise']
            exercises_list.append({
                'id': exercise.get('id'),
                'name': exercise.get('name'),
                'duration': exercise.get('duration'),
                'description': exercise.get('description'),
                'technique': exercise.get('technique'),
                'category': exercise.get('category'),
                'subcategory': exercise.get('subcategory'),
                'effectiveness_score': item['effectiveness_score'],
                'reason_selected': item['reason']
            })
            categories.add(exercise.get('category', ''))
            total_effectiveness += item['effectiveness_score']
        
        avg_effectiveness = total_effectiveness / len(exercises_list) if exercises_list else 0.0
        
        # Генерация рекомендаций
        recommendations = self._generate_recommendations(athlete_profile, selected_exercises)
        
        return {
            'status': 'success',
            'athlete_profile': athlete_profile,
            'warmup_complex': {
                'total_duration': total_duration,
                'exercises': exercises_list,
                'statistics': {
                    'total_exercises': len(exercises_list),
                    'avg_effectiveness': round(avg_effectiveness, 2),
                    'categories_included': list(categories)
                },
                'recommendations': recommendations
            }
        }
    
    def _generate_recommendations(self, athlete_profile: Dict, 
                                 exercises: List[Dict]) -> List[str]:
        # Генерация персональных рекомендаций для спортсмена.
        
        # Args:
        #     athlete_profile: профиль спортсмена
        #     exercises: выбранные упражнения
            
        # Returns: список рекомендаций

        recommendations = [
            "Выполняйте упражнения в указанной последовательности",
            "Следите за техникой выполнения каждого упражнения",
            "Контролируйте пульс во время разминки"
        ]
        
        injuries = athlete_profile.get('injuries', [])
        if injuries:
            recommendations.append(
                "⚠️ При возникновении боли или дискомфорта прекратите упражнение и проконсультируйтесь с тренером"
            )
        
        session_type = athlete_profile.get('session_type', '')
        if session_type == 'competition':
            recommendations.append(
                "Этот комплекс подготовит вас к соревновательной нагрузке. Выполняйте его за 15-20 минут до старта"
            )
        elif session_type == 'recovery':
            recommendations.append(
                "Комплекс направлен на восстановление. Избегайте перегрузок и прислушивайтесь к своему телу"
            )
        
        skill_level = athlete_profile.get('skill_level', '')
        if skill_level == 'beginner':
            recommendations.append(
                "Если какое-то упражнение вызывает затруднения, уменьшите интенсивность или пропустите его"
            )
        
        return recommendations
    
    def _generate_fallback_complex(self, athlete_profile: Dict) -> Dict[str, Any]:
        # Генерация базового комплекса, если нет подходящих упражнений.
        
        # Args: athlete_profile: профиль спортсмена
            
        # Returns: базовый комплекс

        # Ищем универсальные упражнения без противопоказаний
        universal_exercises = [
            ex for ex in self.exercises
            if not ex.get('contraindications') and 
               'beginner' in ex.get('skill_level', [])
        ]
        
        if not universal_exercises:
            # Если даже универсальных нет, возвращаем пустой комплекс с предупреждением
            return {
                'status': 'warning',
                'athlete_profile': athlete_profile,
                'warmup_complex': {
                    'total_duration': 0,
                    'exercises': [],
                    'statistics': {
                        'total_exercises': 0,
                        'avg_effectiveness': 0.0,
                        'categories_included': []
                    },
                    'recommendations': [
                        "⚠️ Не удалось подобрать подходящий комплекс на основе ваших данных.",
                        "Рекомендуется консультация с тренером для составления индивидуальной разминки."
                    ]
                }
            }
        
        # Формируем базовый комплекс из универсальных упражнений
        available_time = athlete_profile.get('available_time', 15)
        selected = []
        used_time = 0
        
        for exercise in universal_exercises[:5]:  # Берем первые 5
            duration = exercise.get('duration', 0)
            if used_time + duration <= available_time:
                selected.append({
                    'exercise': exercise,
                    'effectiveness_score': exercise.get('effectiveness_score', 5.0),
                    'reason': 'Базовое универсальное упражнение'
                })
                used_time += duration
        
        return self._format_result(selected, athlete_profile, used_time)
