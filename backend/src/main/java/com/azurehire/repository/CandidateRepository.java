package com.azurehire.repository;

import com.azurehire.model.Candidate;
import org.springframework.data.mongodb.repository.MongoRepository;

public interface CandidateRepository extends MongoRepository<Candidate, String> {

    boolean existsByEmail(String email);

}
