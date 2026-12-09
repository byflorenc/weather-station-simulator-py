import random
from datetime import datetime

# Типы датчиков: название, единица измерения, диапазон значений
SENSOR_TYPES = {
    "temp-outdoor": ("Температура (улица)", "°C", -30, 35),
    "temp-indoor": ("Температура (помещение)", "°C", 15, 28),
    "humidity": ("Влажность", "%", 20, 100),
    "pressure": ("Давление", "мм рт. ст.", 730, 780),
    "wind": ("Ветер", "м/с", 0, 20),
}


class Events:
    """Наблюдатель: хранит подписчиков и рассылает им события"""

    def __init__(self):
        self.observers = []

    def subscribe(self, observer):
        self.observers.append(observer)

    def publish(self, event):
        event["time"] = datetime.now()
        for observer in self.observers:
            observer.update(event)


events = Events()


# Компоновщик: и датчик, и группа датчиков умеют read()
class Sensor:
    def __init__(self, name, unit, min_value, max_value):
        self.name = name
        self.unit = unit
        self.min = min_value
        self.max = max_value
        self.value = random.uniform(min_value, max_value)

    def read(self):
        step = (random.random() - 0.5) * (self.max - self.min) * 0.1
        self.value = max(self.min, min(self.max, self.value + step))
        return [{"name": self.name, "unit": self.unit, "min": self.min,
                 "max": self.max, "value": round(self.value, 1)}]


class SensorGroup:
    def __init__(self):
        self.children = []

    def add(self, child):
        self.children.append(child)

    def read(self):
        result = []
        for child in self.children:
            result += child.read()
        return result


class WeatherStation:
    def __init__(self, name):
        self.name = name
        self.sensors = SensorGroup()
        self.last = []

    def measure(self):
        self.last = self.sensors.read()
        return self.last


# Фабрики: создают датчики и станции по названию типа
class SensorFactory:
    @staticmethod
    def create(sensor_type):
        if sensor_type not in SENSOR_TYPES:
            raise ValueError("Неизвестный датчик: " + sensor_type)
        name, unit, min_value, max_value = SENSOR_TYPES[sensor_type]
        return Sensor(name, unit, min_value, max_value)


class StationFactory:
    @staticmethod
    def create(name, types):
        station = WeatherStation(name)
        for sensor_type in types:
            station.sensors.add(SensorFactory.create(sensor_type))
        return station


def format_readings(readings):
    return "; ".join(f"{r['name']}: {r['value']} {r['unit']}" for r in readings)


# Наблюдатель 1: журнал записывает каждое событие
class Journal:
    def __init__(self):
        self.entries = []

    def update(self, event):
        time = event["time"].strftime("%H:%M:%S")
        action = "Добавлена станция" if event["type"] == "added" else "Замер"
        self.entries.append(f"{time} · {action} «{event['station']}» · {format_readings(event['readings'])}")


# Наблюдатель 2: собирает все значения и считает статистику
class Aggregator:
    def __init__(self):
        self.data = {}

    def update(self, event):
        for r in event["readings"]:
            if r["name"] not in self.data:
                self.data[r["name"]] = {"unit": r["unit"], "min": r["min"], "max": r["max"], "values": []}
            self.data[r["name"]]["values"].append(r["value"])

    def report(self):
        if not self.data:
            return "Данных пока нет"
        lines = ["ОТЧЁТ ПО ПОГОДЕ", ""]
        for name, info in self.data.items():
            values = info["values"]
            average = sum(values) / len(values)
            filled = round((average - info["min"]) / (info["max"] - info["min"]) * 20)
            lines.append(f"{name} (замеров: {len(values)})")
            lines.append(f"  мин {min(values)}, макс {max(values)}, среднее {average:.1f} {info['unit']}")
            lines.append("  " + "█" * filled + "░" * (20 - filled) + f" диапазон {info['min']}…{info['max']}")
            lines.append("")
        return "\n".join(lines)


journal = Journal()
aggregator = Aggregator()
events.subscribe(journal)
events.subscribe(aggregator)


stations = []


def add_station(name, types):
    station = StationFactory.create(name, types)
    stations.append(station)
    # сразу измеряем, чтобы пользователь увидел значения новой станции
    events.publish({"type": "added", "station": name, "readings": station.measure()})
    return station


def measure_all():
    for station in stations:
        events.publish({"type": "reading", "station": station.name, "readings": station.measure()})


def save_report(filename="weather-report.txt"):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(aggregator.report())


def ask_add_station():
    name = input("Название станции: ").strip()
    if not name:
        print("Название не может быть пустым")
        return
    keys = list(SENSOR_TYPES)
    for number, key in enumerate(keys, 1):
        print(f"  {number}. {SENSOR_TYPES[key][0]}")
    answer = input("Номера датчиков через пробел: ").split()
    if not answer or not all(a.isdigit() and 1 <= int(a) <= len(keys) for a in answer):
        print("Нужно ввести номера из списка")
        return
    station = add_station(name, [keys[int(a) - 1] for a in answer])
    print("Станция добавлена. Значения датчиков:")
    print("  " + format_readings(station.last).replace("; ", "\n  "))


def show_stations():
    if not stations:
        print("Станций пока нет")
    for station in stations:
        print(station.name)
        print("  " + format_readings(station.last).replace("; ", "\n  "))


def show_journal():
    if not journal.entries:
        print("Событий пока нет")
    for entry in reversed(journal.entries[-20:]):
        print(entry)


def main():
    menu = """
=== Погодные наблюдения ===
1. Добавить станцию
2. Показать станции
3. Сделать замер всех станций
4. Сводка
5. Журнал
6. Сохранить отчёт в файл
0. Выход"""
    while True:
        print(menu)
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            ask_add_station()
        elif choice == "2":
            show_stations()
        elif choice == "3":
            measure_all()
            print("Замер выполнен")
        elif choice == "4":
            print(aggregator.report())
        elif choice == "5":
            show_journal()
        elif choice == "6":
            save_report()
            print("Отчёт сохранён в weather-report.txt")
        elif choice == "0":
            break
        else:
            print("Нет такого пункта")


if __name__ == "__main__":
    main()
