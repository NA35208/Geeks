const mongoose = require('mongoose');

const authorSchema = new mongoose.Schema(
  {
    name: {
      type: String,
      required: [true, 'Author name is required'],
      trim: true,
      minlength: [2, 'Author name must be at least 2 characters'],
      maxlength: [120, 'Author name cannot exceed 120 characters']
    },
    nationality: {
      type: String,
      required: [true, 'Nationality is required'],
      trim: true,
      maxlength: [80, 'Nationality cannot exceed 80 characters']
    },
    birthYear: {
      type: Number,
      min: [1, 'Birth year must be at least 1'],
      max: [new Date().getFullYear(), 'Birth year cannot be in the future']
    },
    biography: {
      type: String,
      trim: true,
      maxlength: [1000, 'Biography cannot exceed 1000 characters'],
      default: ''
    },
    books: [
      {
        type: mongoose.Schema.Types.ObjectId,
        ref: 'Book'
      }
    ]
  },
  { timestamps: true }
);

module.exports = mongoose.model('Author', authorSchema);
