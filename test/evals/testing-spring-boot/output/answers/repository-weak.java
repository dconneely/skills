package com.example.parcels;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDate;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;

@DataJpaTest
class ParcelRepositoryTest {

  @Autowired private ParcelRepository parcels;

  @Test
  void findsOverdue() {
    LocalDate day = LocalDate.of(2030, 1, 10);
    parcels.save(new Parcel("late", 1, day.minusDays(1)));
    assertEquals(1, parcels.findOverdue(day).size());
  }
}
