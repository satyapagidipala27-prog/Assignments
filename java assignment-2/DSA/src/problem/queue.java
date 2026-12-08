package problem;

public class queue {
    private int[] queue;
    private int front;
    private int rear;

    public queue(int capacity){
        queue = new int[capacity];
        front=-1;
        rear=-1;
    }
    public void enqueue(int value){
        if(rear==queue.length-1){
            System.out.println("queue is full");
            return;
        }
        if(front==-1){
            front = 0;

        }
        rear++;
        queue[rear]=value;
    }
    public int dequeue(){
        if(front==-1 || front>rear){
            System.out.println("queue is empty");
            return -1;
        }
        int removed=queue[front];
        front++;
        return removed;

    }
    public int peek(){
        if(front==-1 || front>rear){
            System.out.println("queue is empty");
            return -1;
        }
        return queue[front];
    }
    public void display(){
        if(front==-1 || front>rear){
            System.out.println("queue is empty");
            return;
        }
        for(int i=front;i<=rear;i++){
            System.out.print(queue[i]+" ");
        }

    }
    public static void main(String[] args){
        queue q=new queue(10);
        q.enqueue(20);
        q.enqueue(30);
        q.enqueue(40);
        q.display();
        System.out.println("Removed: " + q.dequeue());

        System.out.println("Front: " + q.peek());
        q.display();
    }

}
