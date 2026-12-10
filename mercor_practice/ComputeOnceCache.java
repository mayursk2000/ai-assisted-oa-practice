import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.Callable;


public class ComputeOnceCache<K, V> {

    private static class Entry<V> {
        V value;
        Throwable failure;
        boolean done;
    }

    private final Map<K, Entry<V>> cache = new HashMap<>();

    public V getOrCompute(K key, Callable<V> computation) throws Exception{

        Entry<V> entry;

        boolean owner = false;

        synchronized(cache) {
            entry = cache.get(key);

            if(entry == null){
                entry = new Entry<>();
                cache.put(key, entry);
                owner = true;
            }
        }

        if(owner) {
            V value = null;
            Throwable failure = null;

            try{
                value = computation.call();

            }

            catch(Throwable e){
                failure = e;
            }

            synchronized(entry) {
                entry.value = value;
                entry.failure = failure;
                entry.done = true;
                entry.notifyAll();
            }

            if(failure!=null){
                synchronized(cache ){
                    cache.remove(key, entry);
                }
            }


        }


        synchronized(entry){
            while(!entry.done){
                entry.wait();
            }


            if(entry.failure instanceof Error) {
                throw (Error) entry.failure;
            }

            if(entry.failure != null){
                throw (Exception) entry.failure;
            }

            return entry.value;
        }
    }
    
}