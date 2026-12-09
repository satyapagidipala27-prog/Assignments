
import java.util.Scanner;

class MyCalculator {

    static long power(int n, int p) throws Exception {

        if (n == 0 && p == 0) {
            throw new Exception("n and p should not be zero.");
        }

        if (n < 0 || p < 0) {
            throw new Exception("n or p should not be negative.");
        }

        long result = 1;

        for (int i = 0; i < p; i++) {
            result = Math.multiplyExact(result, n);
        }

        return result;
    }
}

class Solution {
    public static void main(String[] args) {

        try (Scanner scanner = new Scanner(System.in)) {

            while (scanner.hasNextInt()) {
                int n = scanner.nextInt();
                int p = scanner.nextInt();

                try {
                    System.out.println(MyCalculator.power(n, p));
                } catch (Exception e) {
                    System.out.println(e);
                }
            }
        }
    }
}
