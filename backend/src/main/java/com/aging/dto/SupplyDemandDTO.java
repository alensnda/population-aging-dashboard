package com.aging.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;

/**
 * 养老供需散点行（老龄化率 × 每千名老人床位数，颜色映射压力指数）
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class SupplyDemandDTO {

    /** 行政区划代码 */
    private Long adcode;

    /** 地区名 */
    private String regionName;

    /** 60 岁及以上占比（%） */
    private BigDecimal pct60Plus;

    /** 每千名老人机构床位数（张） */
    private BigDecimal bedsPer1000Elderly;

    /** 养老压力指数（[0,1]） */
    private BigDecimal pressureIndex;
}