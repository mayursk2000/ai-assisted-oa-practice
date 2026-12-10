// from start to targer with at most k discount codes

//discount = floor(originalCost/2)

import java.util.*;

class Graph{
    Map<String, Map<String, Integer>> graph = new HashMap<>();

    public void addCity(String city){
        graph.putIfAbsent(city, new HashMap<>());
    }

    public void addRoad(String from, String to, int cost){
        if(cost <=0 ){
            throw new IllegalArgumentException();
        }

        addCity(from);
        addCity(to);

        Integer existing = graph.get(from).get(to);

        if(existing == null || cost < existing){
            graph.get(from).put(to, cost);
        }
    }

    // public long cheapestRoute(String start, String target, int k){
    //     Map<String, long[]> dist = new HashMap<>();

    //     for(String city: graph.keySet()){
    //         long[] costs = new long[k+1];
    //         Arrays.fill(costs, Long.MAX_VALUE);
    //         dist.put(city, costs);
    //     }

    //     PriorityQueue<State> pq = new PriorityQueue<>((a,b)->Long.compare(a.cost, b.cost));
        
        
        
    // }

    static class State {
        String city;
        long cost;
        int used;

        State(String city, long cost, int used) {
            this.city = city;
            this.cost = cost;
            this.used = used;
        }
    }


    public static void main(String[] args){
        Graph network = new Graph();

        network.addRoad("A", "B", 8);
        network.addRoad("B", "D", 8);
        network.addRoad("A", "C", 3);
        network.addRoad("C", "D", 20);

        System.out.println(network.graph);


    }
}