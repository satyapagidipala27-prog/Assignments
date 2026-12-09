import java.util.InputMismatchException;
import java.util.Scanner;

class Solution {
    public static void main(String[] args) {
        try (Scanner scanner = new Scanner(System.in)) {
            try {
                int x = scanner.nextInt();
                int y = scanner.nextInt();
                System.out.print(x / y);
            } catch (ArithmeticException e) {
                System.out.print(e);
            } catch (InputMismatchException e) {
                System.out.print("java.util.InputMismatchException");
            } catch (Exception e) {
                System.out.print(e);
            }
        }
    }
}
