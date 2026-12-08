import java.util.ArrayList;
import java.util.List;

public class BookCollection {
    private final List<Book> books;

    public BookCollection() {
        books = new ArrayList<>();
    }

    public void addBook(Book book) {
        books.add(book);
    }

    public int getSize() {
        return books.size();
    }

    Book getBook(int index) {
        return books.get(index);
    }

    public BookIterator createIterator() {
        return new BookIterator(this);
    }
}
