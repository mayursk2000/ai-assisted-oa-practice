import java.util.*;
import java.util.concurrent.*;

/**
 * Reconstructed practice solution, not a verified Mercor prompt.
 * execute: dependency-aware execution with a bounded worker pool.
 * minimumTimeUnlimitedWorkers: exact ideal duration with unlimited workers.
 * Bounded execution does not guarantee an optimal makespan.
 */
public class TaskPipelineReference {
    public static class Task {
        public final String id;
        public final List<String> dependencies;
        public final int duration; // milliseconds of simulated work
        public final Runnable action;

        public Task(String id, List<String> dependencies,
                    int duration, Runnable action) {
            this.id = id;
            this.dependencies = dependencies;
            this.duration = duration;
            this.action = action;
        }
    }

    private static class Graph {
        final Map<String, Task> tasks = new LinkedHashMap<>();
        final Map<String, List<String>> children = new HashMap<>();
        final Map<String, Integer> indegree = new HashMap<>();
        final List<String> order = new ArrayList<>();
    }

    private Graph validate(List<Task> tasks) {
        Graph graph = new Graph();
        for (Task task : tasks) {
            if (task.id == null || task.dependencies == null ||
                    task.action == null || task.duration < 0) {
                throw new IllegalArgumentException("Invalid task");
            }
            if (graph.tasks.putIfAbsent(task.id, task) != null) {
                throw new IllegalArgumentException("Duplicate task: " + task.id);
            }
            graph.children.put(task.id, new ArrayList<>());
            graph.indegree.put(task.id, task.dependencies.size());
        }

        for (Task task : tasks) {
            Set<String> seen = new HashSet<>();
            for (String dependency : task.dependencies) {
                if (!graph.tasks.containsKey(dependency)) {
                    throw new IllegalArgumentException("Unknown dependency: " + dependency);
                }
                if (!seen.add(dependency)) {
                    throw new IllegalArgumentException("Duplicate dependency: " + dependency);
                }
                graph.children.get(dependency).add(task.id);
            }
        }

        // Validate before running any action; preserve original indegrees.
        Map<String, Integer> remaining = new HashMap<>(graph.indegree);
        Queue<String> ready = new ArrayDeque<>();
        for (String id : graph.tasks.keySet()) {
            if (remaining.get(id) == 0) ready.add(id);
        }
        while (!ready.isEmpty()) {
            String id = ready.remove();
            graph.order.add(id);
            for (String child : graph.children.get(id)) {
                int count = remaining.get(child) - 1;
                remaining.put(child, count);
                if (count == 0) ready.add(child);
            }
        }
        if (graph.order.size() != tasks.size()) {
            throw new IllegalArgumentException("Dependency cycle");
        }
        return graph;
    }

    // Assumes tasks take exactly duration, with no overhead or extra action time.
    // No worker limit: independent tasks can all overlap.
    public long minimumTimeUnlimitedWorkers(List<Task> tasks) {
        Graph graph = validate(tasks);
        Map<String, Long> finish = new HashMap<>();
        long answer = 0;
        for (String id : graph.order) {
            Task task = graph.tasks.get(id);
            long start = 0;
            for (String dependency : task.dependencies) {
                start = Math.max(start, finish.get(dependency));
            }
            long end = start + task.duration;
            finish.put(id, end);
            answer = Math.max(answer, end);
        }
        return answer;
    }

    public void execute(List<Task> tasks, int workerCount)
            throws InterruptedException, ExecutionException {
        if (workerCount < 1) {
            throw new IllegalArgumentException("workerCount must be positive");
        }
        Graph graph = validate(tasks);
        if (tasks.isEmpty()) return;

        Queue<String> ready = new ArrayDeque<>();
        Map<String, Integer> remaining = new HashMap<>(graph.indegree);
        for (String id : graph.tasks.keySet()) {
            if (remaining.get(id) == 0) ready.add(id);
        }

        ExecutorService pool = Executors.newFixedThreadPool(workerCount);
        CompletionService<String> completions = new ExecutorCompletionService<>(pool);
        int running = 0;
        int finished = 0;
        boolean successful = false;
        try {
            while (finished < tasks.size()) {
                while (!ready.isEmpty() && running < workerCount) {
                    Task task = graph.tasks.get(ready.remove());
                    completions.submit(() -> {
                        Thread.sleep(task.duration);
                        task.action.run();
                        return task.id;
                    });
                    running++;
                }

                // Wait for whichever task finishes first, not submission order.
                String completed = completions.take().get();
                running--;
                finished++;
                for (String child : graph.children.get(completed)) {
                    int count = remaining.get(child) - 1;
                    remaining.put(child, count);
                    if (count == 0) ready.add(child);
                }
            }
            successful = true;
        } finally {
            if (successful) pool.shutdown();
            else pool.shutdownNow();
        }
    }

    public static void main(String[] args)
            throws InterruptedException, ExecutionException {
        List<Task> tasks = Arrays.asList(
            new Task("A", Collections.emptyList(), 1000,
                () -> System.out.println("Task A completed")),
            new Task("B", Collections.emptyList(), 2000,
                () -> System.out.println("Task B completed")),
            new Task("C", Arrays.asList("A"), 1500,
                () -> System.out.println("Task C completed")),
            new Task("D", Arrays.asList("B"), 1000,
                () -> System.out.println("Task D completed")),
            new Task("E", Arrays.asList("C", "D"), 2000,
                () -> System.out.println("Task E completed"))
        );
        TaskPipelineReference pipeline = new TaskPipelineReference();
        System.out.println("Unlimited-worker minimum: " +
            pipeline.minimumTimeUnlimitedWorkers(tasks) + " ms");
        long start = System.nanoTime();
        pipeline.execute(tasks, 2);
        long elapsed = TimeUnit.NANOSECONDS.toMillis(System.nanoTime() - start);
        System.out.println("Actual elapsed with 2 workers: " + elapsed + " ms");
    }
}
