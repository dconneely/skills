package com.example.parcels;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDate;
import java.util.List;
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
    parcels.save(new Parcel("later", 1, day.minusDays(5)));
    parcels.save(new Parcel("today", 1, day));
    Parcel done = new Parcel("done", 1, day.minusDays(3));
    done.setStatus(Parcel.Status.DELIVERED);
    parcels.save(done);
    assertEquals(
        List.of("later", "late"),
        parcels.findOverdue(day).stream().map(Parcel::getRecipient).toList());
  }
}
