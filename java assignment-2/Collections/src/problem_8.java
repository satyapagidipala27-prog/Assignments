import java.util.*;
class Task{
    int id;
    String name;
    int priority;
    Task(int id, String name, int priority){
        this.id = id;
        this.name = name;
        this.priority = priority;
    }
    @Override
    public String toString(){
        return "Task ID: " + id +
                ", Name: " + name +
                ", Priority: " + priority;
    }

}
class TaskPriorityQueue {
    private PriorityQueue<Task> queue;
    private Map<Integer, Task> taskMap;

    TaskPriorityQueue() {
        queue = new PriorityQueue<>(Comparator.comparingInt(task -> task.priority));
        taskMap = new HashMap<>();
    }

    public void addTask(Task task) {
        if (taskMap.containsKey(task.id)) {
            System.out.println("Task ID already exists");
        }
        queue.offer(task);
        taskMap.put(task.id, task);
    }

    public Task removeTask() {
        Task task = queue.poll();

        if (task != null) {
            taskMap.remove(task.id);
        }

        return task;
    }
    public void updatePriority(int id, int newPriority) {

        Task task = taskMap.get(id);

        if (task == null) {
            System.out.println("Task not found!");
            return;
        }

        // Remove old task from PriorityQueue
        queue.remove(task);

        // Update priority
        task.priority = newPriority;

        // Insert task again
        queue.offer(task);

        System.out.println("Priority updated successfully!");
    }
    public void displayTasks() {

        PriorityQueue<Task> temp = new PriorityQueue<>(queue);

        while (!temp.isEmpty()) {
            System.out.println(temp.poll());
        }
    }
}
public class problem_8 {
    public static void main(String[] args) {

        TaskPriorityQueue taskQueue = new TaskPriorityQueue();

        // Adding tasks
        taskQueue.addTask(new Task(1, "Complete Assignment", 3));
        taskQueue.addTask(new Task(2, "Prepare Interview", 1));
        taskQueue.addTask(new Task(3, "Study Java", 2));
        taskQueue.addTask(new Task(4, "Read Documentation", 5));

        System.out.println("---- Initial Tasks ----");
        taskQueue.displayTasks();

        // Update priority
        System.out.println("\n---- Updating Priority ----");
        taskQueue.updatePriority(4, 1);

        System.out.println("\n---- After Updating ----");
        taskQueue.displayTasks();

        // Remove highest priority task
        System.out.println("\n---- Removing Highest Priority Task ----");
        System.out.println(taskQueue.removeTask());

        System.out.println("\n---- Remaining Tasks ----");
        taskQueue.displayTasks();
    }
}

