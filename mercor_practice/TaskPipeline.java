import java.util.*;

public class TaskPipeline {

    public static class Task {
        public final String id;
        public final List<String> dependencies;
        public final int duration;

        public final Runnable action;

        public Task(String id, List<String> dependencies, int duration, Runnable action) {
            this.id = id;
            this.dependencies = dependencies;
            this.duration = duration;
            this.action = action;
        }


    }


    public void execute(List<Task> tasks, int workerCount) throws InterruptedException {
        // Implement the logic to execute tasks based on their dependencies and durations
        // This is a placeholder for the actual implementation

        



    }

    public void main(String[] args)
    throws InterruptedException{

        List<Task> tasks = new ArrayList<>();


        tasks.add(new Task("A", Collections.emptyList(), 1000, () -> System.out.println("Task A completed")));
        tasks.add(new Task("B", Collections.emptyList(), 2000, () -> System.out.println("Task B completed")));
        tasks.add(new Task("C", Arrays.asList("A"), 1500, () -> System.out.println("Task C completed")));
        tasks.add(new Task("D", Arrays.asList("B"), 1000, () -> System.out.println("Task D completed")));
        tasks.add(new Task("E", Arrays.asList("C", "D"), 2000, () -> System.out.println("Task E completed")));
        new TaskPipeline().execute(tasks, 2);
    }
}
