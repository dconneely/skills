package com.example.orders;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.jwt;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.math.BigDecimal;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest(OrderController.class)
@Import(SecurityConfig.class)
class OrderControllerTest {

  @Autowired
  private MockMvc mockMvc;

  @MockitoBean
  private OrderRepository orderRepository;

  @MockitoBean
  private JwtDecoder jwtDecoder;

  @Test
  void rejectsRequestsWithoutToken() throws Exception {
    mockMvc.perform(get("/orders/1"))
        .andExpect(status().isUnauthorized());
  }

  @Test
  void getOrderReturnsOrderToAuthenticatedCaller() throws Exception {
    Order order = new Order("customer-1", "COMPLETED", "Desk lamp", new BigDecimal("29.95"));
    order.setId(1L);
    when(orderRepository.findById(1L)).thenReturn(Optional.of(order));

    mockMvc.perform(get("/orders/1").with(jwt()))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.id").value(1))
        .andExpect(jsonPath("$.customerId").value("customer-1"))
        .andExpect(jsonPath("$.status").value("COMPLETED"));
  }

  @Test
  void listOrdersReturnsAllOrders() throws Exception {
    when(orderRepository.findAll()).thenReturn(List.of(
        new Order("customer-1", "COMPLETED", "Desk lamp", new BigDecimal("29.95"))));

    mockMvc.perform(get("/orders").with(jwt()))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.length()").value(1));
  }

  @Test
  void receiptIsReturnedToOrderOwner() throws Exception {
    Order order = new Order("customer-1", "COMPLETED", "Desk lamp", new BigDecimal("29.95"));
    order.setId(1L);
    when(orderRepository.findById(1L)).thenReturn(Optional.of(order));

    mockMvc.perform(get("/orders/1/receipt")
            .with(jwt().jwt(j -> j.subject("customer-1"))))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.orderId").value(1))
        .andExpect(jsonPath("$.customerId").value("customer-1"));
  }

  @Test
  void receiptIsHiddenFromNonOwner() throws Exception {
    Order order = new Order("customer-2", "PENDING", "Notebook set", new BigDecimal("12.40"));
    order.setId(2L);
    when(orderRepository.findById(2L)).thenReturn(Optional.of(order));

    mockMvc.perform(get("/orders/2/receipt")
            .with(jwt().jwt(j -> j.subject("customer-1"))))
        .andExpect(status().isNotFound());
  }

  @Test
  void updateOrderReturnsUpdatedOrder() throws Exception {
    Order updated = new Order("customer-1", "SHIPPED", "USB cable", new BigDecimal("8.99"));
    updated.setId(3L);
    when(orderRepository.save(any(Order.class))).thenReturn(updated);

    mockMvc.perform(put("/orders/3")
            .with(jwt())
            .contentType(MediaType.APPLICATION_JSON)
            .content("{\"customerId\":\"customer-1\",\"status\":\"SHIPPED\","
                + "\"item\":\"USB cable\",\"totalPrice\":8.99}"))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.status").value("SHIPPED"));
  }
}
