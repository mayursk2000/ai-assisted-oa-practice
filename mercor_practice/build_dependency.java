import java.util.*;
public class build_dependency {

    HashMap<String, HashSet<String>> graph = new HashMap<>();
    HashMap<String, Integer> indegree = new HashMap<>();
    public void addProject(String project)
    throws Exception{
        if(!graph.keySet().contains(project)){
            graph.put(project, new HashSet<>());
        }

    }

    public void addDependency(String project, String dependency){
        if(!graph.containsKey(project)){
            graph.put(project, new HashSet<>());
        }

        if(!graph.containsKey(dependency)){
            graph.put(dependency, new HashSet<>());
        }

        if(canReach(project, dependency)){
            throw new IllegalArgumentException("You created a cycle!");
        }

        graph.get(project).add(dependency);

        indegree.putIfAbsent(project, 0);
        indegree.putIfAbsent(dependency, 0);

        indegree.put(project, indegree.get(project)+1);


        
        

    }

    public boolean canReach(String project, String target){
        Stack<String> st = new Stack<>();

        st.add(project);
        HashSet<String> visited = new HashSet<>();

        while(!st.isEmpty()){
            String curr = st.pop();

            if(curr.equals(target)) return true;

            if(visited.contains(curr)){
                continue;
            }

            visited.add(curr);
            if(graph.containsKey(curr)){
                for(String child: graph.get(curr)){
                    st.push(child);
                }
            }
        }

        return false;
    }


    public List<String> buildOrder(){
        HashMap<String, Integer> remaining = new HashMap<>(indegree);

        Queue<String> ready = new ArrayDeque<>();

        List<String> order = new ArrayList<>();

        for(String p: graph.keySet()){
            if(indegree.get(p) == 0){
                ready.add(p);
            }
        }

        while(!ready.isEmpty()){
            String current = ready.remove();
            order.add(current);

            for(String dependant: graph.get(current)){
                remaining.put(dependant, remaining.get(dependant) - 1);

                if(remaining.get(dependant) == 0){
                    ready.add(dependant);
            
                }
            }

        }

        if(order.size() != graph.keySet().size()){
            throw new IllegalArgumentException("Cyclical dependency exists.");
        }
        return order;
    }



}
