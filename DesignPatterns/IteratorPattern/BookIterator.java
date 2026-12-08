import java.util.NoSuchElementException;

public class BookIterator {
    private final BookCollection collection;
    private int index;

    public BookIterator(BookCollection collection) {
        this.collection = collection;
        this.index = 0;
    }

    public boolean hasNext() {
        return index < collection.getSize();
    }

    public Book next() {
        if (hasNext()) {
            return collection.getBook(index++);
        }
        throw new NoSuchElementException("No more books in the collection");
    }
}
