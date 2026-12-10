import java.util.*;

public class ReferralNetwork{

    //user->distinct neighbors

    private Map<String, Set<String>> graph = new LinkedHashMap<>();

    public static class ReachScore {
        public final String userId;
        public final int reach;


        public ReachScore(String userId, int reach) {
            this.userId = userId;
            this.reach = reach;
        }

        public String toString() {
            return userId + " " + reach;
        }
    }


    //Part 1 

    public void addUser(String userId){

        graph.putIfAbsent(userId, new HashSet<>());
    }

    public void addReferral(String referrer, String referred){

        if(referrer.equals(referred)){
            throw new IllegalArgumentException("A user cannot refer themselves");
        }

        addUser(referrer);
        addUser(referred);
        graph.get(referrer).add(referred);

    }

    //Reach is plain dfs

    public void reachTraverse(String userId, Set<String> visited) {
        if (visited.contains(userId)){
            return;
        }

        visited.add(userId);
        
        for(String neighbor: graph.getOrDefault(userId, Collections.emptySet())){
            reachTraverse(neighbor, visited);
        }


    }

    public int reach(String userId) {
        Set<String> visited = new HashSet<>();
        reachTraverse(userId, visited);
        visited.remove(userId); // Exclude the user themselves from the reach count

        return visited.size();
    }

    public List<ReachScore> topKByReach(int k){
        if(k < 0){
            throw new IllegalArgumentException("k must be nonnegative");
        }
        List<ReachScore> reachScores = new ArrayList<>();

        for(String user:graph.keySet()){
            int reach = reach(user);
            reachScores.add(new ReachScore(user, reach));
        }

        reachScores.sort((a,b)-> {
            int comparison = Integer.compare(b.reach, a.reach);
            return comparison != 0 ? comparison : a.userId.compareTo(b.userId);
        });

        if(k > reachScores.size()){
            k = reachScores.size();
        }

        return new ArrayList<>(reachScores.subList(0, k));
        
    }


    //Part 3 Flow Centrality

    public Map<String, Double> flowCentrality() {
       Set<String> vertices = graph.keySet();
       int v = vertices.size();

       List<String> vertexList = new ArrayList<>(vertices);
       Map<String, Integer> index = new HashMap<>();
       for(int i = 0; i < v; i++){
           index.put(vertexList.get(i), i);
       }

       int[][] distance = new int[v][v]; // shortest distance from s to t
       double[][] paths = new double[v][v]; // number of shortest paths from s to t

       double[] centrality = new double[v]; // centrality score for each vertex


        for(int i = 0; i < v; i++){
            for( int j = 0; j < v; j++){
                distance[i][j] = -1;
                paths[i][j] = 0;
            }
            
            distance[i][i] = 0;
            paths[i][i] = 1;


            Queue<Integer> q = new ArrayDeque<>();

            q.add(i);

            while(!q.isEmpty()){
               int current = q.poll();
               
               for(String neighbor: graph.getOrDefault(vertexList.get(current), Collections.emptySet())){
                    int next = index.get(neighbor);
                    if(distance[i][next] == -1){
                        distance[i][next] = distance[i][current] + 1;
                        q.add(next);
                    }

                    if(distance[i][next] == distance[i][current] +1){
                        paths[i][next] += paths[i][current];
                    }
               }
            }
        }


        //computing centrality scores

        for(int s = 0; s < v; s++){
            for(int t = 0; t < v; t++){
                
                if(s == t) continue;

                if(distance[s][t] == -1) continue;

                for(int m = 0; m < v; m++){

                    if( m == s || m == t) continue;

                    if(distance[s][m] == -1 || distance[m][t] == -1) continue;

                    if( distance[s][m] + distance[m][t] == distance[s][t]){
                        centrality[m] += (1.0*paths[s][m] * paths[m][t])/paths[s][t];
                    }


                }

            }
        }
        Map<String, Double> centralityMap = new TreeMap<>();

        for(int i = 0; i < v; i++){
            centralityMap.put(vertexList.get(i), centrality[i]);
        }

        return centralityMap;

    }





    public static void main(String[] args) {
        ReferralNetwork network = new ReferralNetwork();

        network.addReferral("A", "B");
        network.addReferral("A", "C");
        network.addReferral("B", "D");
        network.addReferral("C", "D");
        network.addUser("E");


        //Part2

        for(String user : Arrays.asList("A", "B", "C", "D", "E")){
            System.out.println("reach(" + user + ") = " + network.reach(user));
        }
        System.out.println("Top 3: " + network.topKByReach(3));


        //Part3:
        System.out.println("Centrality: " + network.flowCentrality());
        network.addReferral("D", "E");
        System.out.println("Centrality after D -> E: " + network.flowCentrality());


        //Part4:



    }

}
