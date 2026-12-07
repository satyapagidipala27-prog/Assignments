public class Main {
    public static void main(String[] args) {
        Computer computer = new Computer.Builder()
                .cpu("Intel Core i7")
                .ram("32 GB")
                .storage("1 TB SSD")
                .graphicsCard("NVIDIA GeForce RTX")
                .os("Windows 11")
                .build();

        System.out.println(computer);
    }
}
