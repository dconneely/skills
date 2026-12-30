package com.example.parcels;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import java.time.LocalDate;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class ParcelControllerTest {

  @Test
  void shows() {
    ParcelRepository parcels = mock();
    when(parcels.findById(1L))
        .thenReturn(Optional.of(new Parcel("Ann", 100, LocalDate.of(2030, 1, 2))));
    assertEquals("Ann", new ParcelController(parcels).show(1L).recipient());
  }
}
