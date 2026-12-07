class Solution {
    public static void main(String[] args) throws Exception {
        try (java.util.Scanner scanner = new java.util.Scanner(System.in)) {
            int num = scanner.nextInt();

            Inner.Private instance = new Inner().new Private();
            Object object = instance;

            System.out.println(num + " is " + instance.powerof2(num));
            System.out.println("An instance of class: " + object.getClass().getCanonicalName() + " has been created");
        }
    }

    static class Inner {
        private class Private {
            private String powerof2(int num) {
                return num > 0 && (num & (num - 1)) == 0
                        ? "power of 2"
                        : "not a power of 2";
            }
        }
    }
}
