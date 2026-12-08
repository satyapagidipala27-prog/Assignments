
import java.util.concurrent.*;

class Producer implements Runnable {

    private BlockingQueue<Integer> queue;

    Producer(BlockingQueue<Integer> queue) {
        this.queue = queue;
    }

    @Override
    public void run() {
        try {
            for (int i = 1; i <= 5; i++) {

                queue.put(i);

                System.out.println(
                        "Produced: " + i
                );

                Thread.sleep(500);
            }

        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}

class Consumer implements Runnable {

    private BlockingQueue<Integer> queue;

    Consumer(BlockingQueue<Integer> queue) {
        this.queue = queue;
    }

    @Override
    public void run() {
        try {
            for (int i = 1; i <= 5; i++) {

                int value = queue.take();

                System.out.println(
                        "Consumed: " + value
                );

                Thread.sleep(1000);
            }

        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}

public class problem_7 {

    public static void main(String[] args) {

        // Shared queue with capacity 2
        BlockingQueue<Integer> queue =
                new ArrayBlockingQueue<>(2);

        // Creating producer and consumer threads
        Thread producer =
                new Thread(new Producer(queue));

        Thread consumer =
                new Thread(new Consumer(queue));

        // Starting both threads
        producer.start();
        consumer.start();
    }
}
