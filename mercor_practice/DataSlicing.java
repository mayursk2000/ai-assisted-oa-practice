import java.util.*;

public class DataSlicing {
    
    static class Sale{
        String region;
        String product;
        int units;
        double revenue;


        Sale(String region, String product, int units, double revenue) {
            this.region = region;
            this.product = product;
            this.units = units;
            this.revenue = revenue;
        }


    }

    public List<Sale> filter(
        List<Sale> sales,
        String region,
        String product,
        Integer minUnits) {
            List<Sale> result = new ArrayList<>();

            for(Sale sale : sales) {

                if(region != null && !region.equals(sale.region)) {
                    continue;
                }

                if(product != null && !product.equals(sale.product)) {
                    continue;
                }

                if(minUnits != null && sale.units < minUnits) {
                    continue;
                }

                result.add(sale);
            }

            return result;
        }


        public Map<String, Double> aggregate(
            List<Sale> sale,
            String groupBy,
            String operation
        ) throws IllegalAccessException{

            if(!"region".equals(groupBy) && !"product".equals(groupBy)){
                throw new IllegalAccessException("Invalid grouping field");
            }

            //run a loop for sale , set key to either product or region based on input 
            //calc totals and counts each loop , compute and store the final result
            return new HashMap<String, Double>();
        }
}
