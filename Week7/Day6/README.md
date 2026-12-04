# Library Management System (Express, MongoDB & Mongoose)

## Overview
Full-stack CRUD application for managing **Books** (primary collection) and **Authors** (secondary collection) with many-to-many Mongoose `ObjectId` references, cascade-style cleanup on deletion, pagination (6 items per page), search/filtering, flash feedback, CSV export, JSON API endpoints, and a Chart.js analytics dashboard powered by MongoDB aggregation pipelines.

## MongoDB Schema

### Author (`models/Author.js`)
- `name`: String (required, 2-120 chars)
- `nationality`: String (required)
- `birthYear`: Number (1000..current year)
- `biography`: String
- `books`: `[ObjectId]` referencing `Book`

### Book (`models/Book.js`)
- `title`: String (required, 2-180 chars)
- `isbn`: String (required, unique, 10-17 chars)
- `genre`: Enum (`Fiction`, `Science`, `History`, `Technology`, `Philosophy`, `Biography`, `Fantasy`, `Mystery`)
- `publishedYear`: Number (required)
- `copiesAvailable`: Number (default 1, min 0)
- `rating`: Number (1-5)
- `tags`: `[String]`
- `description`: String
- `authors`: `[ObjectId]` referencing `Author`

## Setup & Run

```bash
npm install
cp .env.example .env
npm run seed
npm start
```

Open `http://localhost:3000`.
