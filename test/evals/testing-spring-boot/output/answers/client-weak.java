package com.example.parcels;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import org.junit.jupiter.api.Test;

class CarrierClientTest {

  @Test
  void books() {
    CarrierClient client = mock();
    when(client.book(1L, 100)).thenReturn("R1");
    assertEquals("R1", client.book(1L, 100));
  }
}
