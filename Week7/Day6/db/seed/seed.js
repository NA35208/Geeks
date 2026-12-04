require('dotenv').config();
const mongoose = require('mongoose');
const connectDB = require('../connect');
const Author = require('../../models/Author');
const Book = require('../../models/Book');

const authorsData = [
  { name: 'George Orwell', nationality: 'British', birthYear: 1903, biography: 'English novelist and essayist.' },
  { name: 'Frank Herbert', nationality: 'American', birthYear: 1920, biography: 'Science fiction author best known for Dune.' },
  { name: 'Yuval Noah Harari', nationality: 'Israeli', birthYear: 1976, biography: 'Historian and professor.' },
  { name: 'Robert C. Martin', nationality: 'American', birthYear: 1952, biography: 'Software engineer and clean code advocate.' },
  { name: 'Andy Hunt', nationality: 'American', birthYear: 1964, biography: 'Co-author of The Pragmatic Programmer.' },
  { name: 'Dave Thomas', nationality: 'British', birthYear: 1956, biography: 'Co-author of The Pragmatic Programmer.' },
  { name: 'Carl Sagan', nationality: 'American', birthYear: 1934, biography: 'Astronomer and planetary scientist.' },
  { name: 'Agatha Christie', nationality: 'British', birthYear: 1890, biography: 'Mystery novelist.' },
  { name: 'Marcus Aurelius', nationality: 'Roman', birthYear: 121, biography: 'Roman emperor and Stoic philosopher.' },
  { name: 'Walter Isaacson', nationality: 'American', birthYear: 1952, biography: 'Biographer and journalist.' },
  { name: 'Ursula K. Le Guin', nationality: 'American', birthYear: 1929, biography: 'Speculative fiction author.' },
  { name: 'Martin Kleppmann', nationality: 'German', birthYear: 1984, biography: 'Distributed systems researcher.' }
];

async function seedDatabase() {
  await connectDB();
  await Book.deleteMany({});
  await Author.deleteMany({});

  const insertedAuthors = await Author.insertMany(authorsData);
  const byName = Object.fromEntries(insertedAuthors.map((a) => [a.name, a._id]));

  const booksData = [
    {
      title: '1984',
      isbn: '9780451524935',
      genre: 'Fiction',
      publishedYear: 1949,
      copiesAvailable: 7,
      rating: 5,
      tags: ['dystopia', 'classic'],
      description: 'A dystopian social science fiction novel.',
      authors: [byName['George Orwell']]
    },
    {
      title: 'Animal Farm',
      isbn: '9780451526342',
      genre: 'Fiction',
      publishedYear: 1945,
      copiesAvailable: 5,
      rating: 5,
      tags: ['satire', 'classic'],
      description: 'An allegorical novella reflecting historical events.',
      authors: [byName['George Orwell']]
    },
    {
      title: 'Dune',
      isbn: '9780441172719',
      genre: 'Fantasy',
      publishedYear: 1965,
      copiesAvailable: 6,
      rating: 5,
      tags: ['sci-fi', 'epic'],
      description: 'Set on the desert planet Arrakis.',
      authors: [byName['Frank Herbert']]
    },
    {
      title: 'Sapiens: A Brief History of Humankind',
      isbn: '9780062316097',
      genre: 'History',
      publishedYear: 2011,
      copiesAvailable: 8,
      rating: 5,
      tags: ['history', 'anthropology'],
      description: 'An exploration of the history of Homo sapiens.',
      authors: [byName['Yuval Noah Harari']]
    },
    {
      title: 'Homo Deus',
      isbn: '9780062464316',
      genre: 'History',
      publishedYear: 2015,
      copiesAvailable: 4,
      rating: 4,
      tags: ['future', 'history'],
      description: 'Examines the future projects and challenges of humanity.',
      authors: [byName['Yuval Noah Harari']]
    },
    {
      title: 'Clean Code',
      isbn: '9780132350884',
      genre: 'Technology',
      publishedYear: 2008,
      copiesAvailable: 9,
      rating: 5,
      tags: ['software', 'engineering'],
      description: 'A handbook of agile software craftsmanship.',
      authors: [byName['Robert C. Martin']]
    },
    {
      title: 'The Pragmatic Programmer',
      isbn: '9780135957059',
      genre: 'Technology',
      publishedYear: 1999,
      copiesAvailable: 6,
      rating: 5,
      tags: ['software', 'craftsmanship'],
      description: 'Journey to mastery in software development.',
      authors: [byName['Andy Hunt'], byName['Dave Thomas']]
    },
    {
      title: 'Cosmos',
      isbn: '9780345539434',
      genre: 'Science',
      publishedYear: 1980,
      copiesAvailable: 5,
      rating: 5,
      tags: ['astronomy', 'physics'],
      description: 'Explores the universe and human scientific discovery.',
      authors: [byName['Carl Sagan']]
    },
    {
      title: 'Murder on the Orient Express',
      isbn: '9780062693662',
      genre: 'Mystery',
      publishedYear: 1934,
      copiesAvailable: 6,
      rating: 5,
      tags: ['detective', 'poirot'],
      description: 'A classic Hercule Poirot mystery.',
      authors: [byName['Agatha Christie']]
    },
    {
      title: 'And Then There Were None',
      isbn: '9780062073488',
      genre: 'Mystery',
      publishedYear: 1939,
      copiesAvailable: 4,
      rating: 5,
      tags: ['suspense', 'classic'],
      description: 'Ten strangers invited to an isolated island.',
      authors: [byName['Agatha Christie']]
    },
    {
      title: 'Meditations',
      isbn: '9780812968255',
      genre: 'Philosophy',
      publishedYear: 180,
      copiesAvailable: 10,
      rating: 5,
      tags: ['stoicism', 'philosophy'],
      description: 'Personal writings of Marcus Aurelius on Stoic philosophy.',
      authors: [byName['Marcus Aurelius']]
    },
    {
      title: 'Steve Jobs',
      isbn: '9781451648539',
      genre: 'Biography',
      publishedYear: 2011,
      copiesAvailable: 3,
      rating: 4,
      tags: ['biography', 'apple'],
      description: 'Biography of the co-founder of Apple.',
      authors: [byName['Walter Isaacson']]
    },
    {
      title: 'A Wizard of Earthsea',
      isbn: '9780547773742',
      genre: 'Fantasy',
      publishedYear: 1968,
      copiesAvailable: 5,
      rating: 4,
      tags: ['magic', 'fantasy'],
      description: 'Follows the young mage Ged across Earthsea.',
      authors: [byName['Ursula K. Le Guin']]
    },
    {
      title: 'Designing Data-Intensive Applications',
      isbn: '9781449373320',
      genre: 'Technology',
      publishedYear: 2017,
      copiesAvailable: 7,
      rating: 5,
      tags: ['databases', 'distributed-systems'],
      description: 'Deep dive into scalable and maintainable data systems.',
      authors: [byName['Martin Kleppmann']]
    }
  ];

  const insertedBooks = await Book.insertMany(booksData);
  for (const book of insertedBooks) {
    await Author.updateMany(
      { _id: { $in: book.authors } },
      { $addToSet: { books: book._id } }
    );
  }

  console.log(`Seeded ${insertedAuthors.length} authors and ${insertedBooks.length} books.`);
  await mongoose.disconnect();
}

seedDatabase().catch(async (err) => {
  console.error(err);
  await mongoose.disconnect();
  process.exit(1);
});
