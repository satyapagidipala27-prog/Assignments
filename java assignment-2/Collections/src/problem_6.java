
import java.util.*;
import java.util.concurrent.*;

public class problem_6 {

    public static void main(String[] args) throws Exception {

        Scanner sc = new Scanner(System.in);

        // Thread-safe map
        ConcurrentHashMap<String, Integer> frequency =
                new ConcurrentHashMap<>();

        // Read multiple paragraphs
        System.out.println("Enter number of paragraphs:");
        int n = Integer.parseInt(sc.nextLine());

        List<String> paragraphs = new ArrayList<>();

        for (int i = 0; i < n; i++) {
            System.out.println("Enter paragraph " + (i + 1) + ":");
            paragraphs.add(sc.nextLine());
        }

        // Create thread pool
        ExecutorService executor =
                Executors.newFixedThreadPool(4);

        // Submit each paragraph as a separate task
        List<Future<?>> futures = new ArrayList<>();

        for (String paragraph : paragraphs) {

            Future<?> future = executor.submit(() -> {

                String[] words = paragraph.toLowerCase()
                        .replaceAll("[^a-z0-9\\s]", "")
                        .split("\\s+");

                for (String word : words) {

                    if (!word.isEmpty()) {
                        frequency.merge(word, 1, Integer::sum);
                    }
                }
            });

            futures.add(future);
        }

        // Wait for all threads to finish
        for (Future<?> future : futures) {
            future.get();
        }

        executor.shutdown();

        // Display results
        System.out.println("\nWord Frequencies:");

        frequency.forEach((word, count) ->
                System.out.println(word + " : " + count));

        sc.close();
    }
}
