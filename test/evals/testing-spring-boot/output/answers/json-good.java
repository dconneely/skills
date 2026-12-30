package com.example.parcels;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.LocalDate;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.json.JsonTest;
import org.springframework.boot.test.json.JacksonTester;

@JsonTest
class ParcelViewTest {

  @Autowired private JacksonTester<ParcelView> json;

  @Test
  void serialises() throws Exception {
    assertThat(json.write(new ParcelView(1L, "Ann", 100, LocalDate.of(2030, 1, 2), null)))
        .isStrictlyEqualToJson("""
            {"id": 1, "recipient": "Ann", "weight_grams": 100, "due": "02/01/2030"}""");
  }
}
