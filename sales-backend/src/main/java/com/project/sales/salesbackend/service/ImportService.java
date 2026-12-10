package com.project.sales.salesbackend.service;

import com.project.sales.salesbackend.document.ImportDocument;
import com.project.sales.salesbackend.document.SalesRawDocument;
import com.project.sales.salesbackend.repository.ImportRepository;
import com.project.sales.salesbackend.repository.SalesRawRepository;
import org.apache.commons.csv.CSVFormat;
import org.apache.commons.csv.CSVParser;
import org.apache.commons.csv.CSVRecord;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

@Service
public class ImportService {

    @Autowired
    private SalesRawRepository salesRawRepository;

    @Autowired
    private ImportRepository importRepository;

    public String processSalesCsv(MultipartFile file, String importId) throws Exception {

        // 1. Créer la fiche d'import (Statut PROCESSING)
        ImportDocument importDoc = new ImportDocument();
        importDoc.setImport_id(importId);
        importDoc.setFile_name(file.getOriginalFilename());
        importDoc.setStatus("PROCESSING");
        importDoc.setCreated_at(LocalDateTime.now());
        importRepository.save(importDoc);

        List<SalesRawDocument> batch = new ArrayList<>();
        int batchSize = 1000;
        int count = 0;

        try (BufferedReader reader = new BufferedReader(new InputStreamReader(file.getInputStream()))) {
            CSVParser csvParser = new CSVParser(reader, CSVFormat.DEFAULT
                    .withFirstRecordAsHeader()
                    .withIgnoreHeaderCase()
                    .withTrim());

            for (CSVRecord record : csvParser) {
                SalesRawDocument doc = new SalesRawDocument();
                doc.setImport_id(importId);
                doc.setSale_id(record.get("sale_id"));
                doc.setDate(record.get("date"));
                doc.setProduct_id(record.get("product_id"));
                doc.setProduct_name(record.get("product_name"));
                doc.setCategory(record.get("category"));

                try {
                    doc.setQuantity(Integer.parseInt(record.get("quantity")));
                    doc.setUnit_price(Double.parseDouble(record.get("unit_price")));
                } catch (NumberFormatException e) {
                    doc.setQuantity(0);
                    doc.setUnit_price(0.0);
                }

                doc.setRegion(record.get("region"));

                batch.add(doc);
                count++;

                if (batch.size() >= batchSize) {
                    salesRawRepository.saveAll(batch);
                    batch.clear();
                }
            }

            if (!batch.isEmpty()) {
                salesRawRepository.saveAll(batch);
            }

            // 2. Mettre à jour le statut à COMPLETED
            importDoc.setStatus("COMPLETED");
            importDoc.setCompleted_at(LocalDateTime.now());
            importRepository.save(importDoc);

            System.out.println("✅ " + count + " lignes de ventes importées avec succès. Import ID : " + importId);
            return "Import terminé avec succès : " + count + " lignes.";

        } catch (Exception e) {
            // En cas d'erreur, on passe le statut à FAILED
            importDoc.setStatus("FAILED");
            importDoc.setCompleted_at(LocalDateTime.now());
            importRepository.save(importDoc);
            throw new Exception("Erreur d'import : " + e.getMessage());
        }
    }
}