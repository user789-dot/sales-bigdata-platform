package com.project.sales.salesbackend.document;

import lombok.Data;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;
import java.time.LocalDateTime;

@Document(collection = "imports")
@Data
public class ImportDocument {

    @Id
    private String id;

    private String import_id;
    private String file_name;
    private String status; // PENDING, PROCESSING, COMPLETED, FAILED
    private LocalDateTime created_at;
    private LocalDateTime completed_at;
}