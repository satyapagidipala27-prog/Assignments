package problem_7;

public class Employee implements Comparable<Employee> {

    public int id;
    public String name;

    public Employee(int id, String name) {
        this.id = id;
        this.name = name;
    }

    @Override
    public String toString() {
        return "Employee{" + "id=" + id + ", name='" + name + '\'' + '}';
    }

    // TreeSet sorting
    @Override
    public int compareTo(Employee other) {
        return Integer.compare(this.id, other.id);
    }

    // HashSet and LinkedHashSet duplicate checking
    @Override
    public boolean equals(Object obj) {
        if (this == obj)
            return true;

        if (!(obj instanceof Employee))
            return false;

        Employee other = (Employee) obj;
        return this.id == other.id;
    }

    @Override
    public int hashCode() {
        return Integer.hashCode(id);
    }
}