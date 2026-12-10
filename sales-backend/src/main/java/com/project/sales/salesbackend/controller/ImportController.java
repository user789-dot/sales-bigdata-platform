package com.project.sales.salesbackend.controller;

import com.project.sales.salesbackend.document.ImportDocument;
import com.project.sales.salesbackend.repository.ImportRepository;
import com.project.sales.salesbackend.service.ImportService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;

@RestController
@RequestMapping("/api/imports")
public class ImportController {

    @Autowired
    private ImportService importService;

    @Autowired
    private ImportRepository importRepository;

    // Route POST : Upload du fichier
    @PostMapping
    public ResponseEntity<String> uploadCsv(
            @RequestParam("file") MultipartFile file,
            @RequestParam("importId") String importId) {
        try {
            String result = importService.processSalesCsv(file, importId);
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            return ResponseEntity.internalServerError().body("Erreur : " + e.getMessage());
        }
    }

    // Route GET : Historique des imports
    @GetMapping
    public ResponseEntity<List<ImportDocument>> getImportHistory() {
        List<ImportDocument> history = importRepository.findAll();
        return ResponseEntity.ok(history);
    }
}