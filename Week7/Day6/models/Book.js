const mongoose = require('mongoose');

const bookSchema = new mongoose.Schema(
  {
    title: {
      type: String,
      required: [true, 'Book title is required'],
      trim: true,
      minlength: [2, 'Title must be at least 2 characters'],
      maxlength: [180, 'Title cannot exceed 180 characters']
    },
    isbn: {
      type: String,
      required: [true, 'ISBN is required'],
      unique: true,
      trim: true,
      match: [/^[0-9Xx-]{10,17}$/, 'ISBN must be 10 to 17 valid characters']
    },
    genre: {
      type: String,
      required: [true, 'Genre is required'],
      enum: ['Fiction', 'Science', 'History', 'Technology', 'Philosophy', 'Biography', 'Fantasy', 'Mystery']
    },
    publishedYear: {
      type: Number,
      required: [true, 'Published year is required'],
      min: [1, 'Published year must be at least 1'],
      max: [new Date().getFullYear() + 1, 'Published year is invalid']
    },
    copiesAvailable: {
      type: Number,
      required: true,
      min: [0, 'Copies cannot be negative'],
      default: 1
    },
    rating: {
      type: Number,
      min: [1, 'Rating must be between 1 and 5'],
      max: [5, 'Rating must be between 1 and 5'],
      default: 4
    },
    tags: [
      {
        type: String,
        trim: true
      }
    ],
    description: {
      type: String,
      trim: true,
      maxlength: [1500, 'Description cannot exceed 1500 characters'],
      default: ''
    },
    authors: [
      {
        type: mongoose.Schema.Types.ObjectId,
        ref: 'Author',
        required: true
      }
    ]
  },
  { timestamps: true }
);

module.exports = mongoose.model('Book', bookSchema);
