//tasks, durations and dependencies
import java.util.*;

class TaskScheduler{
    class Task{

        String id;
        List<String> dependecies;
        int duration;
        public Task(String id, List<String> dependencies, int duration){
            this.id = id;
            this.dependecies = dependencies;
            this.duration = duration;
        }
    }

    HashMap<String, Task> tasks = new HashMap<>();
    public void addTask(String id, int duration, List<String> dependencies){

        if( duration <= 0 || id.isEmpty() || tasks.keySet().contains(id)){
            throw new IllegalArgumentException("Task Parameters are invalid!!");
        }

        
        tasks.put(id, new Task(id, dependencies, duration));
        
    }

    private Map<String, List<String>> buildChildren(){

        Map<String, List<String>> children = new HashMap<>();

        for(String id: tasks.keySet()){
            children.put(id, new ArrayList<>());
        }

        for(Task task: tasks.values()){
            for(String dependency: task.dependecies){
                if(!tasks.containsKey(dependency)){
                    throw new IllegalArgumentException("Unknown dependency " + dependency);
                }

                children.get(dependency).add(task.id);
            }
        }

        return children;
    }


    //counting indorder here
    public Map<String, Integer> dependencyCounts(){
        Map<String, Integer> inorder = new HashMap<>();

        for(Task task: tasks.values()){
            inorder.put(task.id, task.dependecies.size());
        }

        return inorder;
    }


    //toposort to check for no cycles

    public List<String> topologicalOrder(Map<String, List<String>> children){

        Map<String, Integer> remaining = dependencyCounts();


        Queue<String> ready = new ArrayDeque<>();

        List<String> topoOrder = new ArrayList<>();

        for(String id: tasks.keySet()){
            if(remaining.get(id) == 0){
                ready.add(id);
            }
        }

        while(!ready.isEmpty()){
            String current = ready.remove();

            topoOrder.add(current);
            
            for(String child: children.get(current)){
                remaining.put(child, remaining.get(child) - 1);

                if(remaining.get(child) == 0){
                    ready.add(child);
                }
            }

        }

        if(topoOrder.size() != tasks.size()){
            throw new IllegalArgumentException("Cycle Detected!!");
        }

        return topoOrder;
    }

    public Map<String, Integer> earliestFinish(){
        Map<String, List<String>> children = buildChildren();
        List<String> order = topologicalOrder(children);

        Map<String, Integer> finish = new HashMap<>();
        

        for(String id: order){
            Task task = tasks.get(id);
            int start = 0;

            for(String dependency: task.dependecies){
                start = Math.max(start, finish.get(dependency));
            }

            finish.put(id, start+tasks.get(id).duration);
        }

        return finish;
    }


    






    


}