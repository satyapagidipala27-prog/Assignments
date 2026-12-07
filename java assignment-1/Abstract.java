import java.util.Scanner;

abstract class Book {
    String title;

    abstract void setTitle(String title);

    String getTitle() {
        return title;
    }
}

class MyBook extends Book {
    @Override
    void setTitle(String title) {
        this.title = title;
    }
}

class Main {
    public static void main(String[] args) {
        try (Scanner scanner = new Scanner(System.in)) {
            String title = scanner.nextLine();

            MyBook book = new MyBook();
            book.setTitle(title);

            System.out.println("The title is: " + book.getTitle());
        }
    }
}
