package com.example.parcels;

import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDate;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.json.JsonMapper;

class ParcelViewTest {

  @Test
  void serialises() {
    String json = new JsonMapper()
        .writeValueAsString(new ParcelView(1L, "Ann", 100, LocalDate.of(2030, 1, 2), null));
    assertTrue(json.contains("02/01/2030"));
  }
}
