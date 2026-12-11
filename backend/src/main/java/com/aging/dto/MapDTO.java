package com.aging.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;

/**
 * 分省地图数据行
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class MapDTO {

    /** 行政区划代码 */
    private Long adcode;

    /** 地区名 */
    private String regionName;

    /** 60 岁及以上占比（%） */
    private BigDecimal pct60Plus;

    /** 65 岁及以上占比（%） */
    private BigDecimal pct65Plus;

    /** 60 岁及以上人口（人） */
    private Long pop60Plus;

    /** 65 岁及以上人口（人） */
    private Long pop65Plus;
}