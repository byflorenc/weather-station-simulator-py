# UML погодных наблюдений

## Диаграмма классов

```mermaid
classDiagram
    direction LR
    class Sensor {
        +read()
    }
    class SensorGroup {
        +add(child)
        +read()
    }
    class WeatherStation {
        +measure()
    }
    class SensorFactory {
        +create(type)
    }
    class StationFactory {
        +create(name, types)
    }
    class Events {
        +subscribe(observer)
        +publish(event)
    }
    class Journal {
        +update(event)
    }
    class Aggregator {
        +update(event)
        +report()
    }

    SensorGroup o--> Sensor : содержит
    SensorGroup o--> SensorGroup : содержит
    WeatherStation *--> SensorGroup : sensors
    SensorFactory ..> Sensor : создаёт
    StationFactory ..> WeatherStation : создаёт
    StationFactory ..> SensorFactory : использует
    Events --> Journal : уведомляет
    Events --> Aggregator : уведомляет
```

## Диаграмма последовательности

```mermaid
sequenceDiagram
    actor User as Пользователь
    participant Factory as StationFactory
    participant Station as WeatherStation
    participant Group as SensorGroup
    participant Events as Events
    participant Log as Journal
    participant Agg as Aggregator

    Note over User,Agg: Добавление новой станции
    User->>Factory: create(название, датчики)
    Factory-->>User: станция с группой датчиков
    User->>Station: measure()
    Station->>Group: read()
    Group-->>Station: значения всех датчиков
    User->>Events: publish(станция добавлена)
    Events->>Log: update(event)
    Events->>Agg: update(event)

    Note over User,Agg: Замер всех станций
    User->>Station: measure()
    Station->>Group: read()
    User->>Events: publish(замер)
    Events->>Log: update(event)
    Events->>Agg: update(event)
    User->>Agg: report()
```
