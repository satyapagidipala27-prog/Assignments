package problem_7;

import java.util.*;

public class Main {

    public static void main(String[] args) {

        // 1. TreeSet
        Set<Employee> treeSet = new TreeSet<>();

        treeSet.add(new Employee(103, "Rahul"));
        treeSet.add(new Employee(101, "Arun"));
        treeSet.add(new Employee(105, "Priya"));
        treeSet.add(new Employee(102, "Kiran"));
        treeSet.add(new Employee(101, "Duplicate"));

        System.out.println("===== TREE SET =====");

        for (Employee e : treeSet) {
            System.out.println(e);
        }

        // 2. HashSet
        Set<Employee> hashSet = new HashSet<>();

        hashSet.add(new Employee(103, "Rahul"));
        hashSet.add(new Employee(101, "Arun"));
        hashSet.add(new Employee(105, "Priya"));
        hashSet.add(new Employee(102, "Kiran"));
        hashSet.add(new Employee(101, "Duplicate"));

        System.out.println("\n===== HASH SET =====");

        for (Employee e : hashSet) {
            System.out.println(e);
        }

        // 3. LinkedHashSet
        Set<Employee> linkedHashSet = new LinkedHashSet<>();

        linkedHashSet.add(new Employee(103, "Rahul"));
        linkedHashSet.add(new Employee(101, "Arun"));
        linkedHashSet.add(new Employee(105, "Priya"));
        linkedHashSet.add(new Employee(102, "Kiran"));
        linkedHashSet.add(new Employee(101, "Duplicate"));

        System.out.println("\n===== LINKED HASH SET =====");

        for (Employee e : linkedHashSet) {
            System.out.println(e);
        }

        // Validation
        System.out.println("\n===== VALIDATION =====");

        System.out.println("TreeSet size: " + treeSet.size());
        System.out.println("HashSet size: " + hashSet.size());
        System.out.println("LinkedHashSet size: " + linkedHashSet.size());
    }
}