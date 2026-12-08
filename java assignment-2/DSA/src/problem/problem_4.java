package problem;

public class problem_4 {

    private int[] stack;
    private int top;

    // Constructor
    public problem_4(int capacity) {
        stack = new int[capacity];
        top = -1;
    }

    // Insert an element
    public void push(int value) {
        if (top == stack.length - 1) {
            System.out.println("Stack is full");
            return;
        }
        top++;
        stack[top] = value;
    }
    public int pop(int value){
        if (top == -1){
            System.out.println("Stack is empty");
            return -1;
        }
        int removed = stack[top];
        top--;
        return removed;

    }
    public int peek(){
        if (top == -1){
            System.out.println("Stack is empty");
        }
        return stack[top];
    }



    // Display elements
    public void display() {

        for (int i = top; i >= 0; i--) {
            System.out.println(stack[i]);
        }
    }

    public static void main(String[] args) {

        problem_4 s = new problem_4(5);

        s.push(10);
        s.push(20);
        s.push(30);
        s.pop(30);
        System.out.println(s.peek());


        s.display();
    }
}
