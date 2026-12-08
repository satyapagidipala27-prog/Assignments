public class LinkedList {

    class Node {
        int data;
        Node next;

        public Node(int data) {
            this.data = data;
            this.next = null;
        }
    }

    private Node head;

    public void add(int data) {
        Node temp = new Node(data);

        if (head == null) {
            head = temp;
            return;
        }

        Node temp1 = head;

        while (temp1.next != null) {
            temp1 = temp1.next;
        }

        temp1.next = temp;
    }

    public boolean remove(int data) {
        if (head == null) {
            return false;
        }

        if (head.data == data) {
            head = head.next;
            return true;
        }

        Node current = head;

        while (current.next != null) {
            if (current.next.data == data) {
                current.next = current.next.next;
                return true;
            }

            current = current.next;
        }

        return false;
    }

    public void reverse() {
        Node prev = null;
        Node current = head;

        while (current != null) {
            Node nextNode = current.next;
            current.next = prev;
            prev = current;
            current = nextNode;
        }

        head = prev;
    }


    public void display() {
        Node current = head;

        while (current != null) {
            System.out.print(current.data + " ");
            current = current.next;
        }

        System.out.println("null");
    }

    public static void main(String[] args) {
        LinkedList list = new LinkedList();


        list.add(10);
        list.add(20);
        list.add(30);

        list.display();
        list.reverse();
        list.display();

        list.remove(20);
        list.display();

        list.remove(10);
        list.display();
    }
}
