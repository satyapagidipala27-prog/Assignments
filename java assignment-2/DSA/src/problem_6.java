import java.util.*;

public class problem_6 {

    static ArrayList<Stack<Integer>> stacks = new ArrayList<>();

    static int capacity = 3;

    static void push(int value) {

        // If no stack exists, create one
        if (stacks.isEmpty()) {
            stacks.add(new Stack<>());
        }

        // Get the last stack
        Stack<Integer> current = stacks.get(stacks.size() - 1);

        // Check whether it is full
        if (current.size() == capacity) {

            // Create a new stack
            current = new Stack<>();

            stacks.add(current);
        }

        // Insert element
        current.push(value);
    }

    static int pop() {

        // Check whether all stacks are empty
        if (stacks.isEmpty()) {
            throw new EmptyStackException();
        }

        // Get the last stack
        Stack<Integer> current = stacks.get(stacks.size() - 1);

        // Remove the top element
        int removed = current.pop();

        // If stack becomes empty, remove it
        if (current.isEmpty()) {
            stacks.remove(stacks.size() - 1);
        }

        return removed;
    }
    static int peek() {

        if (stacks.isEmpty()) {
            throw new EmptyStackException();
        }

        Stack<Integer> current = stacks.get(stacks.size() - 1);

        return current.peek();
    }
    static boolean isEmpty() {
        return stacks.isEmpty();
    }
    static void display() {

            for(int i = 0; i < stacks.size(); i++) {
                System.out.println("Stack " + (i + 1) + ": " + stacks.get(i));
            }
        }



    public static void main(String[] args) {
        push(10);
        push(20);
        push(30);
        push(40);
        push(50);
        push(60);
        push(70);

        display();

        System.out.println("Popped: " + pop());
        System.out.println("Popped: " + pop());

        display();

        System.out.println("Top: " + peek());
        System.out.println("Empty: " + isEmpty());


    }
}