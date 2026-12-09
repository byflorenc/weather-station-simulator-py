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
