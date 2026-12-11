package com.aging.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;

/**
 * 人口金字塔（分年龄×性别）
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class PyramidDTO {

    /** 行政区划代码（0=全国） */
    private Long region;

    /** 地区名 */
    private String regionName;

    /** 数据年份 */
    private Integer year;

    /** 22 个年龄组（按 ageLower 升序） */
    private List<PyramidGroupDTO> groups;
}