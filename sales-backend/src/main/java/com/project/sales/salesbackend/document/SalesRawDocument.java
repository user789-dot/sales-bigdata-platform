package com.project.sales.salesbackend.document;

import lombok.Data;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;

@Document(collection = "sales_raw")
@Data
public class SalesRawDocument {

    @Id
    private String id;

    private String import_id;
    private String sale_id;
    private String date;
    private String product_id;
    private String product_name;
    private String category;
    private int quantity;
    private double unit_price;
    private String region;
}