import java.util.*;

public class NetworkConnector {
    
    static class Edge {
        int from;
        int to;

        Edge(int from, int to){
            this.from = from;
            this.to = to;
        }
    }

    public int minLinkstoAdd(List<Edge> edges, int n){

        Map<Integer, List<Integer>> graph = new HashMap<>();
        Map<Integer, List<Integer>> reverse = new HashMap<>();

        for(int node = 0; node < n; node++){
            graph.put(node, new ArrayList<>());
            reverse.put(node, new ArrayList<>());
        }
        for(Edge e: edges){
            graph.putIfAbsent(e.from, new ArrayList<>());
            graph.get(e.from).add(e.to);

            reverse.putIfAbsent(e.to, new ArrayList<>());
            reverse.get(e.to).add(e.from);
        }

        boolean[] visited = new boolean[n];
        int[] nextNeighbor = new int[n];
        List<Integer> order = new ArrayList<>();

        for(int node = 0; node < n; node++){
            if(!visited[node]){
                findFinishOrder(node, graph, visited, nextNeighbor, order);
            }
        }

        int[] component = new int[n];
        Arrays.fill(component, -1);

        int count = 0;

        for(int i = order.size() - 1; i>=0; i--){
            int node = order.get(i);

            if(component[node] == -1){
                assignComponent(node, reverse, component, count);
                count++;
            }
        }

        if(count  == 1) return 0;

        boolean[] incoming = new boolean[count];
        boolean[] outgoing = new boolean[count];

        for(Edge edge : edges){
            int from = component[edge.from];
            int to = component[edge.to];

            if(from != to){
                outgoing[from] = true;
                incoming[to] = true;
            }
        }


        int sources = 0;
        int sinks = 0;

        for(int i = 0; i < count; i++){
            if(!incoming[i]) sources++;
            if(!outgoing[i])sinks++;
        }

        return Math.max(sources, sinks);

        
    }

    private void findFinishOrder(int start, Map<Integer, List<Integer>> graph, boolean[] visited, int[] nextNeighbor, List<Integer> order){
        Deque<Integer> stack = new ArrayDeque<>();
        stack.push(start);
        visited[start] = true;

        while(!stack.isEmpty()){
            int current = stack.peek();
            List<Integer> neighbors = graph.get(current);

            if(nextNeighbor[current] < neighbors.size()){
                int next = neighbors.get(nextNeighbor[current]++);

                if(!visited[next]){
                    visited[next] = true;
                    stack.push(next);
                }
                
            } else{
                order.add(stack.pop());
            }
        }
    }

    private void assignComponent(int start, Map<Integer, List<Integer>> reverse, int[] component, int id){
        Deque<Integer> stack = new ArrayDeque<>();

        stack.push(start);

        component[start] = id;

        while(!stack.isEmpty()){
            int current = stack.pop();

            for(int next : reverse.get(current)){
                if(component[next] == -1){
                    component[next] = id;
                    stack.push(next);
                }
            }
        }
    }

    public static void main(String[] args){
        NetworkConnector network = new NetworkConnector();

        List<Edge> edge = Arrays.asList(
            new Edge(0,1),
            new Edge(1,0),
            new Edge(1,2),
            new Edge(2, 3),
            new Edge(3,2),
            new Edge(6,2),
            new Edge(3,5),
            new Edge(3, 7),
            new Edge(3,4)
            
        );

        System.out.println(network.minLinkstoAdd(edge, 8));
    }
}
