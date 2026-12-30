package com.example.parcels;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

/** Stores the history of parcels. */
public interface MovementRepository extends JpaRepository<Movement, Long> {

  List<Movement> findByParcelId(Long parcelId);
}
