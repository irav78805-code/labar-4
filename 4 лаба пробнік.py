from enum import Enum
from dataclasses import dataclass
from datetime import time, datetime
import time as t_module

# 1. ПЕРЕЛІЧУВАНИЙ ТИП (Enum)
class DayOfWeek(Enum):
    MONDAY = "Понеділок"
    TUESDAY = "Вівторок"
    WEDNESDAY = "Середа"
    THURSDAY = "Четвер"
    FRIDAY = "П'ятниця"

@dataclass
class Teacher:
    name: str
    department: str

# 3. БАЗОВИЙ КЛАС ТА МАГІЧНІ МЕТОДИ
@dataclass
class Event:
    subject: str
    teacher: Teacher
    room: str
    start_time: time
    end_time: time

    def __post_init__(self):
        if self.start_time >= self.end_time:
            raise ValueError("Час початку не може бути пізніше або рівним часу кінця!")

    def __str__(self):
        return f"{self.subject} ({self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}) | Ауд: {self.room}"

    def __repr__(self):
        return f"Event(subject='{self.subject}', room='{self.room}')"

# 4. НАСЛІДУВАННЯ
class Lecture(Event):
    def __str__(self):
        return f"[Лекція] {super().__str__()} | Викладач: {self.teacher.name}"

class Practice(Event):
    def __str__(self):
        return f"[Практика] {super().__str__()} ({self.teacher.department})"

class Exam(Event):
    def __init__(self, subject, teacher, room, start_time, end_time, assistant: str):
        super().__init__(subject, teacher, room, start_time, end_time)
        self.assistant = assistant

    def __str__(self):
        return f"!!! ЕКЗАМЕН !!! {super().__str__()} | Асистент: {self.assistant}"

# 5. КЛАС-МЕНЕДЖЕР
class Schedule:
    def __init__(self, day: DayOfWeek):
        self.day = day
        self.items = [] 

    def __add__(self, other):
        if isinstance(other, Event):
            new_schedule = Schedule(self.day)
            new_schedule.items = self.items.copy()
            new_schedule.items.append(other)
            return new_schedule
        raise TypeError("До розкладу можна додавати лише об'єкти типу Event!")

    def __iter__(self):
        sorted_items = sorted(self.items, key=lambda x: x.start_time)
        return iter(sorted_items)

    def check_collision(self, new_event: Event):
        class CollisionChecker:
            def __init__(self, schedule, event):
                self.schedule = schedule
                self.event = event
                self.start_time_mark = None

            def __enter__(self):
                self.start_time_mark = datetime.now()
                print(f"\n[Система] Перевірка аудиторії для: {self.event.subject}...")
                for existing in self.schedule.items:
                    if existing.room == self.event.room:
                        if not (self.event.end_time <= existing.start_time or 
                                self.event.start_time >= existing.end_time):
                            raise ValueError(f"Аудиторія {self.event.room} вже зайнята!")
                return self

            def __exit__(self, exc_type, exc_val, exc_tb):
                duration = (datetime.now() - self.start_time_mark).total_seconds()
                if duration > 2:
                    print(f" [!] Тайм-аут: Перевірка тривала {duration:.2f}с. Статус: Expired.")
                if exc_type is None:
                    self.schedule.items.append(self.event)
                    print("Система: Подію успішно додано до розкладу.")
                else:
                    print(f"Система: Виникла помилка: {exc_val}")
                return False 
        return CollisionChecker(self, new_event)

# 6. ДЕМОНСТРАЦІЯ 
if __name__ == "__main__":
    teacher_zh = Teacher("Жуков С.О.", "САІТ")
    my_schedule = Schedule(DayOfWeek.MONDAY)

    # 1. Демонстрація оператора +
    my_schedule = my_schedule + Lecture("Програмування", teacher_zh, "322", time(12, 0), time(13, 30))
    my_schedule = my_schedule + Practice("Системний аналіз", teacher_zh, "405", time(10, 0), time(11, 30))
    print("--- ДЕМОНСТРАЦІЯ __str__ (зручний вивід) ---")
    for event in my_schedule:
        print(event)

    print("\n--- ДЕМОНСТРАЦІЯ __repr__ (технічний вивід) ---")
    print(my_schedule.items)

    print("\n--- ДЕМОНСТРАЦІЯ КОНТЕКСТНОГО МЕНЕДЖЕРА ---")
    exam1 = Exam("Математика", teacher_zh, "101", time(8, 30), time(11, 0), "Петренко А.")
    # Імітація тайм-ауту
    with my_schedule.check_collision(exam1):
        print("Імітація тривалої обробки даних...")
        t_module.sleep(2.2) 

    # Імітація конфлікту з обробкою помилки
    conflict_event = Practice("Фізика", teacher_zh, "405", time(10, 30), time(12, 0))
    
    print("\n--- ДЕМОНСТРАЦІЯ КОНФЛІКТУ (обробка помилки) ---")
    try:
        with my_schedule.check_collision(conflict_event):
            print("Цей рядок не має вивестися, бо виникне помилка")
    except ValueError as e:
        print(f"Контекстний менеджер перехопив проблему: {e}")