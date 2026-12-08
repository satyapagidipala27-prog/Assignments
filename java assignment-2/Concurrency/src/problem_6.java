
import java.util.concurrent.Semaphore;

class ComputerLab {

    // Only 3 employees can use computers simultaneously
    private static final Semaphore semaphore = new Semaphore(3);

    public static void useComputer(int employeeId) {

        try {
            System.out.println("Employee " + employeeId +
                    " is waiting for a computer.");

            // Acquire a permit
            semaphore.acquire();

            System.out.println("Employee " + employeeId +
                    " is using a computer.");

            // Simulate computer usage
            Thread.sleep(2000);

            System.out.println("Employee " + employeeId +
                    " has finished using the computer.");

        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();

        } finally {
            // Release permit only if it was acquired
            // (see improved implementation below)
        }
    }
}

public class problem_6
{

    public static void main(String[] args) {

        for (int i = 1; i <= 10; i++) {

            final int employeeId = i;

            Thread t = new Thread(() ->
                    ComputerLab.useComputer(employeeId));

            t.start();
        }
    }
}
