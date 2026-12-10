package com.project.sales.salesbackend.repository;

import com.project.sales.salesbackend.document.ImportDocument;
import org.springframework.data.mongodb.repository.MongoRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface ImportRepository extends MongoRepository<ImportDocument, String> {
}