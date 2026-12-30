package com.example.parcels;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.time.LocalDate;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

@WebMvcTest(ParcelController.class)
@Import(SecurityConfig.class)
class ParcelControllerTest {

  private static final RequestPostProcessor CLERK = user("a").roles("CLERK");
  private static final RequestPostProcessor OTHER = user("b").roles("DRIVER");

  @Autowired private MockMvc mvc;
  @MockitoBean private ParcelRepository parcels;

  private int register(String recipient, int weight, RequestPostProcessor who) throws Exception {
    String body = """
        {"recipient": "%s", "weight_grams": %d, "due": "2030-01-02"}""".formatted(recipient, weight);
    when(parcels.save(any())).thenAnswer(call -> call.getArgument(0));
    return mvc.perform(post("/parcels").with(who).contentType(MediaType.APPLICATION_JSON).content(body))
        .andReturn().getResponse().getStatus();
  }

  @Test
  void registers() throws Exception {
    org.junit.jupiter.api.Assertions.assertEquals(201, register("Ann", 30_000, CLERK));
    org.junit.jupiter.api.Assertions.assertEquals(403, register("Ann", 100, OTHER));
    org.junit.jupiter.api.Assertions.assertEquals(400, register(" ", 100, CLERK));
    org.junit.jupiter.api.Assertions.assertEquals(400, register("Ann", 30_001, CLERK));
  }

  @Test
  void shows() throws Exception {
    when(parcels.findById(1L))
        .thenReturn(Optional.of(new Parcel("Ann", 100, LocalDate.of(2030, 1, 2))));
    mvc.perform(get("/parcels/1").with(OTHER)).andExpect(status().isOk());
    mvc.perform(get("/parcels/2").with(OTHER)).andExpect(status().isNotFound());
    mvc.perform(get("/parcels/1")).andExpect(status().isUnauthorized());
  }
}
