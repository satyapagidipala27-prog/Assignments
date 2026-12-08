
import java.util.concurrent.locks.ReentrantReadWriteLock;

class SharedResource {

    private int data = 0;

    // ReadWriteLock
    private final ReentrantReadWriteLock lock =
            new ReentrantReadWriteLock();

    // Reader method
    public void read(int readerId) {

        lock.readLock().lock();

        try {
            System.out.println("Reader " + readerId +
                    " is reading: " + data);

            Thread.sleep(1000);

            System.out.println("Reader " + readerId +
                    " finished reading.");

        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        } finally {
            lock.readLock().unlock();
        }
    }

    // Writer method
    public void write(int value, int writerId) {

        lock.writeLock().lock();

        try {
            System.out.println("Writer " + writerId +
                    " is writing...");

            Thread.sleep(1500);

            data = value;

            System.out.println("Writer " + writerId +
                    " updated data to: " + data);

        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        } finally {
            lock.writeLock().unlock();
        }
    }
}

public class problem_8 {

    public static void main(String[] args) {

        SharedResource resource = new SharedResource();

        // Creating reader threads
        Thread r1 = new Thread(() -> resource.read(1));
        Thread r2 = new Thread(() -> resource.read(2));
        Thread r3 = new Thread(() -> resource.read(3));

        // Creating writer threads
        Thread w1 = new Thread(() -> resource.write(100, 1));
        Thread w2 = new Thread(() -> resource.write(200, 2));

        // Starting threads
        r1.start();
        r2.start();
        w1.start();
        r3.start();
        w2.start();
    }
}
