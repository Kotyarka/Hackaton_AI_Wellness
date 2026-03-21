package com.example.socialapp.utils

import com.example.socialapp.data.models.*

object SampleData {

    fun getSamplePosts(): List<Post> = listOf(
        Post(
            id = "1",
            author = "Алексей",
            content = "Отличная тренировка сегодня! Пробежал 10 км 🏃‍♂️",
            likes = 15,
            comments = listOf(
                Comment(author = "Мария", content = "Молодец! 💪"),
                Comment(author = "Дмитрий", content = "Крутой результат!")
            )
        ),
        Post(
            id = "2",
            author = "Екатерина",
            content = "Новый рекорд в жиме лежа! 80 кг 🏋️‍♀️",
            likes = 42,
            comments = listOf(
                Comment(author = "Анна", content = "Поздравляю! 🔥")
            )
        ),
        Post(
            id = "3",
            author = "Иван",
            content = "Футбольный матч в субботу, кто со мной? ⚽",
            likes = 8,
            comments = listOf(
                Comment(author = "Сергей", content = "Я в деле!"),
                Comment(author = "Андрей", content = "Буду!")
            )
        )
    )

    fun getSampleNews(): List<News> = listOf(
        News(
            id = "1",
            title = "Россия выиграла чемпионат мира по футболу",
            content = "Сборная России одержала победу над Бразилией со счетом 3:2 в финальном матче.",
            date = "15 марта 2024"
        ),
        News(
            id = "2",
            title = "Новый рекорд в легкой атлетике",
            content = "Российский спортсмен установил новый мировой рекорд в беге на 100 метров - 9.82 секунды.",
            date = "14 марта 2024"
        ),
        News(
            id = "3",
            title = "Зимняя Олимпиада 2026: подготовка идет полным ходом",
            content = "Организаторы Олимпийских игр представили обновленную программу соревнований.",
            date = "13 марта 2024"
        )
    )

    fun getSampleEvents(): List<Event> = listOf(
        Event(
            id = "1",
            name = "Футбольный матч",
            sportType = "Футбол",
            creator = "Ванек",
            currentParticipants = 6,
            maxParticipants = 12,
            latitude = 55.751244,
            longitude = 37.618423,
            locationName = "Стадион 'Лужники'"
        ),
        Event(
            id = "2",
            name = "Утренняя йога",
            sportType = "Йога",
            creator = "Анна",
            currentParticipants = 4,
            maxParticipants = 10,
            latitude = 55.755826,
            longitude = 37.6173,
            locationName = "Парк Горького"
        ),
        Event(
            id = "3",
            name = "Баскетбольная тренировка",
            sportType = "Баскетбол",
            creator = "Максим",
            currentParticipants = 8,
            maxParticipants = 10,
            latitude = 55.7879,
            longitude = 37.5771,
            locationName = "Спорткомплекс 'Динамо'"
        ),
        Event(
            id = "4",
            name = "Велосипедная прогулка",
            sportType = "Велоспорт",
            creator = "Елена",
            currentParticipants = 3,
            maxParticipants = 15,
            latitude = 55.7333,
            longitude = 37.5833,
            locationName = "Парк 'Сокольники'"
        )
    )
}