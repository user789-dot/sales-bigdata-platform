package com.project.sales.salesbackend.repository;

import com.project.sales.salesbackend.document.SalesRawDocument;
import org.springframework.data.mongodb.repository.MongoRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface SalesRawRepository extends MongoRepository<SalesRawDocument, String> {

}