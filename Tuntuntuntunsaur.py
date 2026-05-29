from abc import ABC, abstractmethod
from datetime import date, timedelta
from enum import Enum
from typing import List


class GoalType(Enum):
    """Перерахування для цілей тренувань користувача."""
    LOSE_WEIGHT = "Схуднення"
    GAIN_MUSCLE = "Набір маси"
    MAINTAIN = "Підтримка"


# ==============================================================================
# ІЄРАРХІЯ КЛАСІВ АКТИВНОСТЕЙ (Рівень 1-3)
# ==============================================================================

class Activity(ABC):
    """
    Рівень 1: Абстрактний базовий клас для всіх видів активностей.
    """

    def __init__(self, name: str, duration: int, act_date: date):
        if not isinstance(name, str):
            raise TypeError("Назва активності має бути рядком (str)")
        if not isinstance(duration, int):
            raise TypeError("Тривалість має бути цілим числом (int)")
        if not isinstance(act_date, date):
            raise TypeError("Дата має бути об'єктом datetime.date")
        if duration <= 0:
            raise ValueError("Тривалість тренування має бути більшою за 0 хвилин")

        self.name: str = name
        self.duration: int = duration
        self.act_date: date = act_date

    @abstractmethod
    def calories_burned(self, user_weight: float) -> float:
        """Абстрактний метод для розрахунку спалених калорій."""
        pass

    def __str__(self) -> str:
        return f"{self.name} від {self.act_date.strftime('%Y-%m-%d')} ({self.duration} хв)"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', duration={self.duration}, act_date={self.act_date})"

    def __lt__(self, other: 'Activity') -> bool:
        """Потрібно передавати вагу для точного порівняння, спрощено порівнюємо за тривалістю,
        якщо вага невідома, або перевизначаємо в спадкоємцях."""
        if not isinstance(other, Activity):
            return NotImplemented
        return self.duration < other.duration

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Activity):
            return NotImplemented
        return self.name == other.name and self.duration == other.duration and self.act_date == other.act_date


class DistanceActivity(Activity, ABC):
    """
    Рівень 2: Абстрактний клас для активностей, що передбачають рух на дистанцію.
    """

    def __init__(self, name: str, duration: int, act_date: date, distance: float):
        super().__init__(name, duration, act_date)
        if not isinstance(distance, (int, float)):
            raise TypeError("Дистанція має бути числом (float або int)")
        if distance <= 0:
            raise ValueError("Дистанція має бути більшою за 0 км")
        self.distance: float = float(distance)


class Running(DistanceActivity):
    """
    Рівень 3: Клас для відстеження бігу.
    """

    def __init__(self, duration: int, act_date: date, distance: float):
        super().__init__("Біг", duration, act_date, distance)
        self.pace: float = duration / distance if distance > 0 else 0.0

    def calories_burned(self, user_weight: float) -> float:
        # Формула з підказки: 1.0 * вага * дистанція
        return 1.0 * user_weight * self.distance


class Swimming(DistanceActivity):
    """
    Рівень 3: Клас для відстеження плавання.
    """

    def __init__(self, duration: int, act_date: date, distance: float, style: str):
        super().__init__("Плавання", duration, act_date, distance)
        if not isinstance(style, str):
            raise TypeError("Стиль плавання має бути рядком")
        self.style: str = style

    def calories_burned(self, user_weight: float) -> float:
        # Інтенсивне плавання спалює приблизно 8 ккал/хв для середньої ваги
        return self.duration * 8.0


class WeightTraining(Activity):
    """
    Рівень 2: Клас для силових тренувань.
    """

    def __init__(self, duration: int, act_date: date, exercises_count: int, total_weight: float):
        super().__init__("Силове тренування", duration, act_date)
        if not isinstance(exercises_count, int) or not isinstance(total_weight, (int, float)):
            raise TypeError("Некоректні типи даних для вправ або ваги")
        if exercises_count <= 0 or total_weight <= 0:
            raise ValueError("Кількість вправ та вага мають бути більшими за 0")

        self.exercises_count: int = exercises_count
        self.total_weight: float = float(total_weight)

    def calories_burned(self, user_weight: float) -> float:
        return self.duration * 6.0 + (self.total_weight * 0.02)


# ==============================================================================
# КЛАС ХАРЧУВАННЯ
# ==============================================================================

class Meal:
    """Клас для обліку прийомів їжі та БЖВ."""

    def __init__(self, name: str, calories: float, proteins: float, fats: float, carbs: float):
        if not isinstance(name, str):
            raise TypeError("Назва їжі має бути рядком")
        for macro in [calories, proteins, fats, carbs]:
            if not isinstance(macro, (int, float)):
                raise TypeError("Калорії та БЖВ мають бути числовими значеннями")
            if macro < 0:
                raise ValueError("Показники харчування не можуть бути від'ємними")

        self.name: str = name
        self.calories: float = float(calories)
        self.proteins: float = float(proteins)
        self.fats: float = float(fats)
        self.carbs: float = float(carbs)

    def __add__(self, other: 'Meal') -> 'Meal':
        """Магічний метод для сумування двох прийомів їжі."""
        if not isinstance(other, Meal):
            return NotImplemented
        return Meal(
            name=f"Комбінований прийом ({self.name} + {other.name})",
            calories=self.calories + other.calories,
            proteins=self.proteins + other.proteins,
            fats=self.fats + other.fats,
            carbs=self.carbs + other.carbs
        )

    def __str__(self) -> str:
        return f"{self.name}: {self.calories:.1f} ккал (Б:{self.proteins}г, Ж:{self.fats}г, В:{self.carbs}г)"


# ==============================================================================
# ПРОФІЛЬ КОРИСТУВАЧА ТА ТРЕКЕР
# ==============================================================================

class UserProfile:
    """Клас профілю користувача з розрахунком метрик."""

    def __init__(self, name: str, age: int, weight: float, height: float, goal: GoalType):
        if not isinstance(name, str) or not isinstance(age, int) or not isinstance(goal, GoalType):
            raise TypeError("Некоректні типи основних параметрів профілю")
        if not isinstance(weight, (int, float)) or not isinstance(height, (int, float)):
            raise TypeError("Вага та зріст мають бути числами")
        if age <= 0 or weight <= 0 or height <= 0:
            raise ValueError("Вік, вага та зріст повинні бути більшими за 0")

        self.name: str = name
        self.age: int = age
        self.weight: float = float(weight)
        self.height: float = float(height)  # у см
        self.goal: GoalType = goal

    def bmi(self) -> float:
        """Розрахунок індексу маси тіла."""
        height_m = self.height / 100
        return self.weight / (height_m ** 2)

    def daily_calorie_goal(self) -> float:
        """Денна норма калорій залежно від мети."""
        # Базовий обмін речовин (спрощений варіант)
        bmr = 10 * self.weight + 6.25 * self.height - 5 * self.age + 5
        if self.goal == GoalType.LOSE_WEIGHT:
            return bmr - 400
        elif self.goal == GoalType.GAIN_MUSCLE:
            return bmr + 400
        return bmr


class FitnessTracker:
    """Центральний клас системи фітнес-трекера (Фасад)."""

    def __init__(self, user: UserProfile):
        if not isinstance(user, UserProfile):
            raise TypeError("Користувач повинен бути об'єктом UserProfile")
        self.user: UserProfile = user
        self.activities: List[Activity] = []
        self.meals: List[Meal] = []

    def log_activity(self, activity: Activity) -> None:
        """Логування нового тренування."""
        if not isinstance(activity, Activity):
            raise TypeError("Об'єкт не є валідною активністю")
        self.activities.append(activity)

    def log_meal(self, meal: Meal) -> None:
        """Логування прийому їжі."""
        if not isinstance(meal, Meal):
            raise TypeError("Об'єкт не є валідним прийомом їжі")
        self.meals.append(meal)

    def __len__(self) -> int:
        """Повертає сумарну кількість записів активностей та їжі."""
        return len(self.activities) + len(self.meals)

    def daily_summary(self, target_date: date) -> None:
        """Виведення підсумків за конкретний день."""
        day_activities = [a for a in self.activities if a.act_date == target_date]

        # Виправлено: просто рахуємо калорії з усіх доданих страв
        consumed = sum(m.calories for m in self.meals)
        burned = sum(a.calories_burned(self.user.weight) for a in day_activities)

        print(f"\n📊 ЗВІТ ЗА {target_date.strftime('%Y-%m-%d')} 📊")
        print(f"👤 Користувач: {self.user.name} | ІМТ: {self.user.bmi():.1f}")
        print(f"🔥 Спалено калорій: {burned:.1f} ккал")
        print(f"🍏 Спожито калорій: {consumed:.1f} ккал / Ціль: {self.user.daily_calorie_goal():.1f} ккал")
        print("🏋️ Тренування:")
        if not day_activities:
            print("  - Немає записів про тренування за цей день.")
        for act in day_activities:
            print(f"  - {act} (Спалено: {act.calories_burned(self.user.weight):.1f} ккал)")

    # --- Додатковий функціонал ---
    def get_badges(self) -> List[str]:
        """Система досягнень (Бейджі)."""
        badges = []
        total_running_dist = sum(a.distance for a in self.activities if isinstance(a, Running))

        if total_running_dist >= 10:
            badges.append("🏃 Марафонець-початківець (пробіг більше 10 км)")
        if len(self.activities) >= 3:
            badges.append("🔥 Спортсмен (виконано 3+ тренування)")
        if self.user.bmi() < 25:
            badges.append("💪 У формі (Здоровий індекс маси тіла)")

        return badges if badges else ["Поки немає досягнень. Більше тренуйтеся!"]

    def weekly_report(self) -> str:
        """Тижневий звіт та порівняння з минулим тижнем."""
        today = date.today()
        this_week_start = today - timedelta(days=7)
        prev_week_start = today - timedelta(days=14)

        this_week_cals = sum(
            a.calories_burned(self.user.weight) for a in self.activities if this_week_start <= a.act_date <= today)
        prev_week_cals = sum(a.calories_burned(self.user.weight) for a in self.activities if
                             prev_week_start <= a.act_date < this_week_start)

        report = f"\n📆 ТИЖНЕВИЙ АНАЛІЗ ПРОГРЕСУ 📆\n"
        report += f"Спалено за цей тиждень: {this_week_cals:.1f} ккал\n"
        report += f"Спалено за минулий тиждень: {prev_week_cals:.1f} ккал\n"

        if this_week_cals > prev_week_cals:
            report += f"📈 Прогрес: Ви спалили на {this_week_cals - prev_week_cals:.1f} ккал більше, ніж минулого тижня! Так тримати!"
        elif this_week_cals < prev_week_cals:
            report += f"📉 Аналіз: Активність впала на {prev_week_cals - this_week_cals:.1f} ккал. Час піднажати!"
        else:
            report += "⚖️ Стабільність: Показники ідентичні минулому тижню."
        return report


# ==============================================================================
# БЛОК НАОЧНОЇ ДЕМОНСТРАЦІЇ РОБОТИ (Зручно запускати!)
# ==============================================================================

if __name__ == "__main__":
    print("🚀 Ініціалізація системи фітнес-трекера...")

    try:
        # 1. Створення профілю користувача
        user = UserProfile(name="Владислав", age=20, weight=75.0, height=182.0, goal=GoalType.LOSE_WEIGHT)
        tracker = FitnessTracker(user)

        # 2. Створення тренувань (Поточний тиждень)
        today = date.today()
        run1 = Running(duration=45, act_date=today, distance=8.5)
        swim1 = Swimming(duration=30, act_date=today, distance=1.2, style="Брас")
        weight1 = WeightTraining(duration=50, act_date=today, exercises_count=6, total_weight=1200.0)

        # Тренування на минулому тижні (для тесту порівняння прогресу)
        old_date = today - timedelta(days=9)
        old_run = Running(duration=30, act_date=old_date, distance=4.0)

        # Логування активностей
        tracker.log_activity(run1)
        tracker.log_activity(swim1)
        tracker.log_activity(weight1)
        tracker.log_activity(old_run)

        # 3. Робота з їжею (Демонстрація магічного методу __add__)
        burger = Meal("Бургер", calories=550, proteins=25, fats=22, carbs=45)
        cola = Meal("Кола", calories=140, proteins=0, fats=0, carbs=35)

        # Використовуємо перегружений оператор + 🍔 + 🥤
        cheat_meal = burger + cola
        tracker.log_meal(cheat_meal)

        # 4. Виведення результатів у консоль
        print("\n--- 1. Перевірка магічного методу __len__ ---")
        print(f"Загальна кількість записів у трекері: {len(tracker)}")

        print("\n--- 2. Денний звіт ---")
        tracker.daily_summary(today)

        print("\n--- 3. Перевірка магічного методу __add__ для Meal ---")
        print(f"Окремо бургер: {burger}")
        print(f"Окремо кола: {cola}")
        print(f"Результат додавання (+): {cheat_meal}")

        print("\n--- 4. Перевірка системи досягнень (Бейджі) ---")
        print("Отримані нагороди:")
        for badge in tracker.get_badges():
            print(badge)

        print(tracker.weekly_report())

        print("\n--- 5. Демонстрація роботи валідації (Обробка помилок) ---")
        print("Спроба створити користувача з від'ємним віком:")
        UserProfile(name="Помилка", age=-5, weight=70, height=170, goal=GoalType.MAINTAIN)

    except ValueError as e:
        print(f"❌ Спіймано валідаційну помилку (ValueError): {e}")
    except TypeError as e:
        print(f"❌ Спіймано помилку типу даних (TypeError): {e}")

# Дяков Богдан Вікторович.
# Номер группи: 6.04.F4. Системний аналіз та наука про дані